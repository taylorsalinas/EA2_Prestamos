# Arquitectura EA2

```mermaid
flowchart LR
  C[Navegador] -->|"localhost:8080"| F["frontend / proxy<br/>server.py"]
  subgraph net["Red Docker ea2-net"]
    F -->|"/api/* a floci:4566"| G
    subgraph emu["Floci (volumen floci-data)"]
      G["API Gateway REST<br/>stage dev"] --> L["Lambda Python 3.12<br/>app.handler"]
      D[("DynamoDB<br/>ea2-prestamos")]
    end
    L -->|"GetItem / PutItem"| D
  end
  T[Terraform] -.->|"localhost:4566"| emu
```

La Lambda se ejecuta en un contenedor propio que Floci crea dentro de ea2-net.
