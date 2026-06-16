# HMS-1 RBAC Role-Permission Matrix

## Role Inventory
- `registration_clerk`
- `nurse`
- `admin`

## Permission Naming Convention
- `patient:create`
- `patient:read`
- `patient:update`

## Default Policy
- Deny by default for unknown roles, missing roles, and unknown permissions.
- Requests with missing or invalid JWT claims are rejected before RBAC evaluation.

## Matrix

| Role | patient:create | patient:read | patient:update | Notes |
|---|---|---|---|---|
| `registration_clerk` | Allow | Allow | Allow | May manage demographic and contact data only. |
| `nurse` | Deny | Allow | Allow | May update contact data and clinical notes. |
| `admin` | Deny | Allow | Deny | Read-only operational access with PHI masking. |

## Exception Handling
- Missing role claim: `403 Forbidden`
- Unknown permission mapping: `403 Forbidden`
- Invalid or expired token: `401 Unauthorized`

## Traceability
- FR-5
- NFR-1
- NFR-2