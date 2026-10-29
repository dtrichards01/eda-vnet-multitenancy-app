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
| P6 | **G6** Tenant view of service health, alarms and deviations from Platform nodes | State and alarms live in the Platform namespace | None. Proven in R1 and R5: traffic flows, but the tenant sees BridgeDomain `Unknown` and empty alarm and traffic panels |
| P7 | **G8** Restrict which namespaces an app may write to | Platform security control | None |
| P8 | **Per-namespace number ranges.** App intents are denied writes to IndexAllocationPool, and Namespace bootstrap copies identical ranges into every namespace, so collisions are the default | Platform change: per-namespace range overrides in `bootstrap`, or allow apps to manage pools | The Platform creates `tenancy-*-pool` in each tenant namespace |
| P9 | **Bug:** eda-api's Keycloak URL ends in a dot that `NO_PROXY` does not match, so user management fails behind a proxy. Each reinstall drops the fix | Product bug | `scripts/eda-api-noproxy-fix.sh` after every install |
| P10 | **Services app source access.** The Gogs source returns 401 since 26.8.1, so the fork was rebuilt from the public OCI image. Every Services release needs a rebase | Nokia owns the source and release cadence | Fork generator `svc-dev/make_fork.py` re-applies the patches |
| P11 | **Documentation:** a missing `.metadata.name` in `ui-default-columns` breaks Edit silently. The catalog card shows the installed version of an app ID even from another catalog | Docs and UX | Noted (R6) |
| P12 | **G7, narrowed by R3:** the transaction summary list and summary reads are not namespace-filtered. Tenants see every transaction's description, user and time. Revert, restore, execution results and inputs are already scoped | Core API change | Ask Platform operators to keep descriptions generic |

## Out of scope, observed in related lab work

- Every write to a resource's spec from a Kubernetes client becomes an EDA transaction. The transaction list can be filtered by user, but such entries cannot be hidden or marked as system activity. External status writes do not reach the UI state. This affected our firewall collector, which now writes only on change. Nokia's Push Pull Provider in 26.12 is expected to address it.

## Recommendation

Our side is complete for handover: R1, R3, R5 and R6 are done. R2 and R4 are offered if Nokia proceeds. Hand over with P1 to P4 as the blockers for a supported product. P5, P6, P8 and P12 are needed for a usable tenant experience; P6 matters most, because a tenant cannot see that a working service is working. P7 is a security hardening item. P9 to P11 are bugs and housekeeping.
