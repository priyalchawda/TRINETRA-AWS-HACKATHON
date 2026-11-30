# Suggested DynamoDB design

Use on-demand capacity initially. Add GSIs based on actual query patterns and keep PII out of public list endpoints.

| Table | Partition key | Sort key | Purpose |
|---|---|---|---|
| Users | `userId` | — | Cognito subject, role, preferences |
| Complaints | `complaintId` | — | Complaint record and current status |
| ComplaintHistory | `complaintId` | `eventAt` | Append-only status/evidence events |
| Providers | `providerId` | — | Verified hospital/ambulance profiles |
| ProviderAvailability | `providerId` | `updatedAt` | Timestamped availability updates |
| Donors | `donorId` | — | Consent-controlled donor profile |
| Helplines | `serviceId` | — | Admin-managed directory and verification metadata |
| Notifications | `userId` | `createdAt` | Notification delivery history |

Store images/audio in private S3 buckets; persist object keys, not public object URLs. Use TTL for temporary upload sessions and define retention/deletion policies for personal data.
