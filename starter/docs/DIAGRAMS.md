# Architecture Diagrams

## Logical service layout

```mermaid
flowchart LR
    User[Internet user] --> DNS[DNS]
    DNS --> Proxy[Reverse proxy / TLS]

    subgraph Edge[Public edge boundary]
        Proxy
    end

    subgraph Private[Private application network]
        API[Web/API service]
        Dashboard[Internal dashboard]
        Worker[Background worker]
        Queue[Queue]
        DB[(Relational database)]
        Monitor[Monitoring and logs]
    end

    Proxy --> API
    Admin[Admin / VPN network] --> Dashboard
    API --> Queue
    Queue --> Worker
    API --> DB
    Worker --> DB
    API --> Monitor
    Worker --> Monitor
    Proxy --> Monitor
```

## Two-server placement

```mermaid
flowchart TB
    Internet((Internet)) --> ALB[Server 1: reverse proxy / TLS]
    ALB --> Web[Server 1: web/API service]

    subgraph Server2[Server 2: private services]
        Dashboard[Internal dashboard]
        Worker[Background worker]
        Queue[Queue]
        DB[(Database)]
        Observability[Monitoring and log collector]
    end

    Web --> Queue
    Web --> DB
    Worker --> Queue
    Worker --> DB
    Web --> Observability
    Worker --> Observability
    Dashboard --> Observability

    Admin[Restricted admin network] --> Dashboard
```

## Trust boundaries

1. Public traffic stops at the reverse proxy and TLS boundary.
2. Web/API traffic crosses into private application services.
3. Database and queue access is restricted to application identities and
   private network rules.
4. Administrative access is separated from public user traffic.

