# EDA VNET Multi-Tenancy Concept: Issue Triage

Lab: EDA 26.8.1. Builds: Services v7.0.1-xns2 (dev fork) and Service Tenancy v0.2.1, both from the private catalog only. Date: 2026-10-29.

Each issue is either **Resolve** (we close it, or close it enough for the concept, before handover) or **Park** (a platform change only Nokia can make; our workaround is noted). Gap IDs G1 to G8 match Section 20 of the v2.0 requirements document.

## Resolve (our side, before handover)

| # | Issue | Proposed action | Priority | Status |
|---|---|---|---|---|
| R1 | Dataplane of the tenant VNETs not yet validated | Reuse spare client links on the existing fabric, test, then clean up | Now | **Passed**, see below |
| R2 | Tenant UI: the BridgeInterface interface picker is empty for tenants (interim for G5) | In the fork, point the picker at the tenant's own Granted Interfaces, which tenants can already read | If Nokia proceeds | Deferred |
| R3 | G7 not tested: can tenants see or revert other namespaces' transactions? | Test with the tenant-a and tenant-b users and record the result as evidence | Now (important) | **Tested**, mostly native, one leak (see below) |
| R4 | Device-level name clash: two namespaces using the same BridgeDomain name on one leaf collide in the mac-vrf name (part of G3) | Fork guard: refuse a tenant BridgeDomain that would clash on a shared node, or require a tenant prefix | Later | Deferred |
| R5 | Tenant dashboard shows "No permission" panels (alarms, traffic rate) | Grant the tenant role read on its own namespace's alarms; hide or accept panels that need Platform data (G6) | Now (demo) | **Done**, see below |
| R6 | Tenant and Granted Interface tables had no name column; Edit failed with "Resource not found" | `ui-default-columns` must include `.metadata.name` | — | **Done in v0.2.1** |
| R7 | A Tenant shows grant rows (a selector or a name), and the tenant's Granted Interfaces show resolved ports, so the two looked out of step | Tenant status lists the resolved ports; the table shows the count and a summary | Now | **Done in v0.2.2** |
| R8 | Tenant UI "No permission" on the Services dashboards (VNET, BridgeDomain, Router), Discovered Endpoints and Home | Role table rules, own namespace only: `.namespace.resources`, `.alarms`, `.node`, `.apps`, `.clienttables` | Now | **Done** (panels load; node-based data is empty, see P6) |
| R9 | Tenant navigation shows Platform pages and a generic Home | Not done on our side. Parked as P14 with a proposed solution | — | **Parked (P14)** |
| R10 | Tenant BridgeDomain, BridgeInterface and VNET status stays `Unknown` (G6, root cause below) | Fork fix: make the Services state handlers read node state from the BridgeDomainDeployment's `nodeNamespace`. Or a Tenancy-app bridge that publishes oper state and learned MACs to the tenant | If Nokia proceeds | Proposed |

### R1 result (2026-10-29, `scripts/tnt-r1.sh apply|test|cleanup`)

Spare client links on `clab-srl-leaf-spine-dcgw` were used. Each was up, with no subinterface and no VNET label, so the Platform services on `eth1` were not touched.

| Tenant | Host (eth2) | Leaf port | Address |
|---|---|---|---|
| tenant-a | client-1 | srl-leaf-2 e1-5 | 10.99.0.1/24 |
| tenant-a | client-2 | srl-leaf-1 e1-6 | 10.99.0.2/24 |
| tenant-b | client-5 | srl-leaf-6 e1-5 | 10.99.0.3/24 |
| tenant-b | client-6 | srl-leaf-5 e1-6 | 10.99.0.4/24 |

- The Platform admin granted the ports on each Tenant (untagged). Each tenant user then added the BridgeInterfaces to its own VNET, logged in as that tenant. Transactions 134228 to 134231 all succeeded, and only the expected leaves were configured.
- Both tenants use the same subnet. Pings succeed within each tenant and fail between tenants (12 of 12 as expected). The failure is therefore isolation, not routing.
- Each leaf's tenant mac-vrf learns its local host's MAC and gets the remote host's MAC over EVPN on the tenant's own VXLAN interface (tenant-a `vxlan0.10000`, tenant-b `vxlan0.11000`, both from the tenant ranges).
- The EDA tenant view: each user sees only its own Granted Interfaces, and the VNET status lists the right nodes. The BridgeDomain `operationalState` stays `Unknown` while traffic flows. This confirms G6 (P6).
- Cleanup removed the addresses, BridgeInterfaces and grants. The four leaf ports are back to description and admin-state only.
- **Live demo (left in place):** tenant-a alone, in DC1 (`R1_TENANTS=tenant-a tnt-r1.sh apply`, transactions 134281 and 134282). client-1 and client-2 ping each other over EVPN. There is no DCI, so DC1 to DC2 traffic is not expected.

### Alarm test (`R1_TENANTS=tenant-a scripts/tnt-r1.sh alarm`)

client-1's `eth2` was taken down for 60 s, which also takes srl-leaf-2 e1-5 down, then brought back up.

| View | Link down | Link back up |
|---|---|---|
| admin, Platform namespace | Interface `srl-leaf-2-ethernet-1-5` Down. Alarms: `InterfaceDown` (critical), `InterfaceMemberDown` (major) | Interface Up, alarms cleared, ping restored |
| tenant-a, own namespace | **No alarms.** BridgeDomain `tenant-a-l2` and VNET `vnet-a` `Unknown` | Unchanged: `Unknown` |

A tenant cannot see a fault on its own service. This is the clearest evidence for G6 (P6). A pre-existing `InterfaceTransceiverDown` alarm on the containerlab port is a lab artefact.

### Why tenant status is `Unknown` (`scripts/tnt-state-diag.sh`)

The service is deployed and has attachments. `Unknown` comes from where the state intents look. They run in the BridgeDomain's namespace (tenant-a) and read leaf state under that namespace's `.node` tables. The leaves are registered in the Platform namespace.

| EDB data, live clients attached | tenant-a | Platform namespace |
|---|---|---|
| `.apps.bridgedomain` nodes (leaf-1, leaf-2) and 5 BridgeInterfaces | Present, each `unknown` | — |
| `.node.srl.network-instance` `tenant-a-l2` (mac-vrf) | **No rows** | **up** on leaf-1 and leaf-2 |
| mac-vrf subinterfaces | **No rows** | 5: client ports up, unwired e1-20 ports down |

With the node lookup fixed, vnet-a would correctly report **Degraded**: the two e1-20 demo ports are unwired, and the client ports are up. The same lookup gap explains the missing tenant alarms (the alarms raised from these state handlers) and the empty tenant client table (P13). The configuration side already writes to the node namespace (fork `nodeNamespace`); the state and alarm side does not.

### R3 result: G7 transaction scoping (`scripts/tnt-r3.sh`)

tenant-a acted against two throwaway probe transactions: one by admin in the Platform namespace and one by tenant-b in its own namespace. Restore was only ever dry-run. The probes were deleted afterwards.

| Action by tenant-a | On own transaction | On tenant-b's or the Platform's |
|---|---|---|
| Revert (real, and dry run) | Allowed; reverted the change | **403** `NoPermissionToRevertTransaction`; nothing changed |
| Restore (dry run) | — | **403** `NoAccessToCoreItem` (transaction/restore) |
| Read execution result | Allowed | **403** |
| Read input resources | Allowed | HTTP 200 but empty, `limitedAccess: true` |
| Read node config and resource diffs | Allowed | Refused (400, namespace or group missing) |
| **List and read summaries** | Allowed | **Allowed: every transaction in the system is visible**, with its free-text description, username, time, success and commit hash |

So G7 is mostly native in 26.8.1. Content and revert are scoped per namespace. **What remains for Nokia:** the transaction summary list is not filtered by namespace. Each tenant can see who changed what, and when, across all tenants and the Platform, through the descriptions.

It cannot be hidden by role either (`scripts/tnt-txn-hide.sh`). With `urlRules` set to `none` on `/core/transaction/v2/result/summary`, or on all of `/core/transaction/**`, the tenant still lists every transaction, and its own commits keep working. Transaction endpoints are open to every signed-in user.

### R8 result: tenant UI permissions (`scripts/tnt-users.sh dash`)

| Page | EQL table it reads | Before | After |
|---|---|---|---|
| Home dashboard: alarms | `.namespace.alarms.v1.alarm` | 403 | 200, empty |
| Home dashboard: traffic rate | `.namespace.node.srl.interface.traffic-rate` | 403 | 200, empty |
| BridgeDomain dashboard: VLANs | `.namespace.apps.bridgedomain.vlan` | 403 | 200 |
| BridgeDomain dashboard: statistics | `.namespace.node.normal...bridgedomain.statistics` | 403 | 200, empty |
| Router dashboard | `.namespace.apps.router.status` | 403 | 200 |
| Discovered Networks Endpoints | `.namespace.clienttables.networks` | 403 | 200, empty |
| Any of these on the Platform namespace | | 403 | **403** |

Networks Client Providers is a cluster-scoped System Administration resource, so tenants always see "No permission" there. R9 hides it from their menu.

Endpoints test: Network Client Provider instances were created for tenant-a, tenant-b and the Platform namespace while R1 traffic was flowing. The Platform table listed only the Platform's own endpoints (bd-1, bd-2 and bd-5). The tenant tables were empty. The tenant MACs being learned on the same leaves appeared in neither table. The instances were removed afterwards.

### R5 result: tenant dashboard (`scripts/tnt-users.sh dash`)

The namespace dashboard's panels use these EQL tables: `.namespace.alarms.v1.alarm`, `.namespace.node.srl.interface.traffic-rate` and `.namespace.resources...`. The `vnet-builder` role had read on resources only, so alarms and traffic returned 403 ("No permission").

- The role now also has read on `.namespace.alarms.**` and `.namespace.node.**`. The role is namespace-scoped, so this covers only the tenant's own namespace; Platform queries still return 403.
- The panels now load without errors, but they are **empty**. Tenant namespaces have no nodes, and alarms and interface state are raised in the Platform namespace. The BridgeDomain count shows `Unknown`. The permission noise is fixed; the empty panels are G6.

## Park (hand to Nokia)

| # | Gap | Why it needs Nokia | Our workaround in the concept |
|---|---|---|---|
| P1 | **G1** Cross-namespace interface reference on BridgeInterface, RoutedInterface and VLAN selectors (model on `routerRef`/`bridgeDomainRef`) | Product API change | Fork adds `interfaceNamespace` to BridgeInterface only |
| P2 | **G2** Place tenant services on Platform-owned nodes, including routed services (Router, IRB) | Core placement behaviour | Fork adds `nodeNamespace` to BridgeDomainDeployment for L2 only. IRB and Router not done |
| P3 | **G3** Fabric-wide uniqueness across namespaces (EVI, VNI, tunnel index, route targets, VLAN and subinterface on shared ports, device names) | Needs a fabric-wide allocator or checks | Per-tenant ranges on the Tenant, enforced by the fork. Explicit route targets refused |
| P4 | **G4** Native reference grant (Gateway API ReferenceGrant style), enforced for every app, the UI and the API | Must be server-side to be trusted | Enforced only inside our fork, so other apps and direct paths are not covered |
| P5 | **G5** Tenant-scoped autocomplete for Platform interfaces | UI and platform feature | Granted Interfaces list in the tenant namespace, plus R2 |
| P6 | **G6** Tenant view of service health, alarms and deviations from Platform nodes | State and alarms live in the Platform namespace | None. Proven in R1, R5 and the alarm test: traffic flows, but the tenant sees BridgeDomain `Unknown`, empty panels, and no alarm when its port goes down |
| P7 | **G8** Restrict which namespaces an app may write to | Platform security control | None |
| P8 | **Per-namespace number ranges.** App intents are denied writes to IndexAllocationPool, and Namespace bootstrap copies identical ranges into every namespace, so collisions are the default | Platform change: per-namespace range overrides in `bootstrap`, or allow apps to manage pools | The Platform creates `tenancy-*-pool` in each tenant namespace |
| P9 | **Bug:** eda-api's Keycloak URL ends in a dot that `NO_PROXY` does not match, so user management fails behind a proxy. Each reinstall drops the fix | Product bug | `scripts/eda-api-noproxy-fix.sh` after every install |
| P10 | **Services app source access.** The Gogs source returns 401 since 26.8.1, so the fork was rebuilt from the public OCI image. Every Services release needs a rebase | Nokia owns the source and release cadence | Fork generator `svc-dev/make_fork.py` re-applies the patches |
| P11 | **Documentation:** a missing `.metadata.name` in `ui-default-columns` breaks Edit silently. The catalog card shows the installed version of an app ID even from another catalog | Docs and UX | Noted (R6) |
| P12 | **G7, narrowed by R3:** the transaction summary list and summary reads are not namespace-filtered. Tenants see every transaction's description, user and time. Revert, restore, execution results and inputs are already scoped | Core API change. A role cannot remove it: `urlRules` `none` is ignored for transaction endpoints | Keep descriptions generic; hide the Transactions page from tenant menus (R9, cosmetic only) |
| P13 | **Endpoints for tenant services (part of G6).** The Network Client Provider only reads nodes in the namespace it watches. Tenant MACs on Platform-owned leaves appear in neither the tenant nor the Platform client table | Services app / NCP change | None (R10 proposed; same root cause as the `Unknown` status) |
| P14 | **UI shows pages the user cannot use.** Tenants see Platform and System Administration pages (Transactions, Networks Client Providers) that return "No permission" | UI change | **Proposed solution:** (1) hide navigation entries and pages the user's roles cannot read; (2) a default navigation panel and Home dashboard per role or namespace, set by the Platform admin. The UI can already store personal and shared panels (`user-storage` `panels/`) and hide built-in panels per user (`hiddenPanels`); it needs an admin-managed per-role default. Cosmetic only; access is already enforced by the API |

## Harder to address

G1 to G4 and G6 (P1 to P4 and P6) are architectural. They change how EDA scopes resources, nodes, numbers and state to namespaces, so they cannot be patched in one app. G6 is the one tenants notice first: a working, or broken, service looks `Unknown` to its owner. P8 and P12 to P14 are contained product changes.

Not needed for tenants: IP, IP-in-subnet and subnet allocation pools. Services references only index pools, and IRB addresses are explicit.

## Out of scope, observed in related lab work

- Every write to a resource's spec from a Kubernetes client becomes an EDA transaction. The transaction list can be filtered by user, but such entries cannot be hidden or marked as system activity. External status writes do not reach the UI state. This affected our firewall collector, which now writes only on change. Nokia's Push Pull Provider in 26.12 is expected to address it.

## Recommendation

Our side is complete for handover: R1, R3 and R5 to R8 are done, and R9 is parked as P14. R2, R4 and R10 are offered if Nokia proceeds. Hand over with P1 to P4 as the blockers for a supported product. P5, P6, P8 and P12 to P14 are needed for a usable tenant experience; P6 matters most, because a tenant cannot see that a working service is working. P7 is a security hardening item. P9 to P11 are bugs and housekeeping.
