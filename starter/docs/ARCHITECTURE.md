# Infrastructure and Security Design

This is a design exercise for a fictional company. It does not provision AWS
resources or connect to any external system.

## Design goals

- Keep public traffic restricted to the reverse proxy.
- Keep application, dashboard, worker, database, and queue services on private
  network segments.
- Separate synchronous web traffic from background processing.
- Make health, readiness, logs, and rollback observable.
- Use least privilege and runtime secret injection.

## Proposed layout

See [`DIAGRAMS.md`](DIAGRAMS.md) for the Mermaid source diagram.

### Server 1 — Edge and web tier

- Public DNS and TLS terminate at a reverse proxy/load balancer.
- Only ports 80/443 are public.
- The reverse proxy forwards allowed requests to the web/API service.
- The internal dashboard is available only through an authenticated private
  route or VPN/admin network.

### Server 2 — Private application tier

- API services accept traffic only from the reverse proxy or trusted internal
  security group.
- The background worker consumes jobs from the queue.
- The database accepts connections only from the API and worker services.
- The queue accepts connections only from API and worker services.
- Monitoring and log collection use private access.

## Network and firewall boundaries

- Internet → reverse proxy: TCP 443, and TCP 80 only for redirecting to TLS.
- Reverse proxy → web/API: private application port only.
- Web/API → database and queue: private service ports only.
- Worker → database and queue: private service ports only.
- Administrative access: restricted management network, VPN, or bastion with
  audited access.
- No database, queue, dashboard, or worker port is directly internet-facing.

## Availability, backup, and rollback

- Run multiple web/API instances behind the reverse proxy where capacity
  requires it.
- Use rolling or blue/green deployments with health and readiness gates.
- Back up the database on a scheduled basis and test restoration regularly.
- Store backups separately from the primary host and encrypt them.
- Keep the previous known-good application image available for rollback.
- Roll back when readiness checks fail, error rates increase, or a release
  causes a material regression.

## Secrets and access control

- Never commit real tokens, passwords, certificates, or cloud credentials.
- Inject secrets at runtime from a secret manager or protected CI variables.
- Use separate identities for deployment, application access, monitoring, and
  administration.
- Grant only the permissions each identity needs.
- Rotate secrets and audit access.

## Example AWS mapping

| Concern | Possible AWS service |
|---|---|
| DNS | Route 53 |
| TLS and public entry point | Application Load Balancer with ACM |
| Web/API compute | ECS on Fargate or EC2 Auto Scaling |
| Background worker | ECS service or separate worker task |
| Database | Amazon RDS |
| Queue | Amazon SQS |
| Object/backups | Amazon S3 |
| Secrets | AWS Secrets Manager or SSM Parameter Store |
| Logs and metrics | CloudWatch |
| Network boundaries | VPC, private subnets, security groups, and network ACLs |

These are mapping examples only; no account, deployment, or pricing estimate is
required.

