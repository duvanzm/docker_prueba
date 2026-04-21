# Flujo completo del proyecto: AWS + Airflow + Docker + Master + 3 Workers

Esta guía está pensada para montar el proyecto completo desde cero.

El orden es este:

1. Preparar la infraestructura en AWS
2. Diseñar la red y la seguridad
3. Entender la arquitectura de Airflow
4. Preparar Docker y el repositorio
5. Configurar y levantar el `master`
6. Configurar y levantar `worker-1`, `worker-2` y `worker-3`
7. Ejecutar las primeras tareas
8. Validar que todo el flujo funciona

La idea es que no tengas que saltar entre documentos para entender qué va primero y qué depende de qué.

## 1) Arquitectura objetivo

Vamos a desplegar:

- 1 VM `master`
- 3 VMs `worker`
- 1 base PostgreSQL externa compartida

### Qué corre en el `master`

- `rabbitmq`
- `airflow-apiserver`
- `airflow-scheduler`
- `airflow-triggerer`
- `airflow-dag-processor`
- `airflow-init`

### Qué corre en cada `worker`

- `airflow-worker`

### Qué base de datos usa el proyecto

La metadata DB y el result backend de Celery están en PostgreSQL externo:

- host: `51.222.142.204`
- puerto: `5432`
- base: `seniles_db`

## 2) Infraestructura en AWS

Antes de tocar Airflow, define primero la red completa.

## 2.1) Crear la VPC

Crea una VPC, por ejemplo:

- nombre: `airflow-vpc`
- CIDR: `10.0.0.0/16`

### Por qué este CIDR

Te permite dividir la red en varias subredes privadas y públicas sin quedarte corto.

## 2.2) Crear las subredes

Recomendación:

- subred pública `master-public-subnet`: `10.0.1.0/24`
- subred privada `worker-private-subnet-a`: `10.0.2.0/24`
- subred privada `worker-private-subnet-b`: `10.0.3.0/24`
- subred privada `worker-private-subnet-c`: `10.0.4.0/24`

### Distribución sugerida

- `master` en `10.0.1.0/24`
- `worker-1` en `10.0.2.0/24`
- `worker-2` en `10.0.3.0/24`
- `worker-3` en `10.0.4.0/24`

## 2.3) Crear el Internet Gateway

Crea un `Internet Gateway` y asígnalo a la VPC.

Ejemplo:

- nombre: `airflow-igw`

### Para qué sirve

Permite salida a internet desde subredes públicas y acceso web o SSH controlado hacia recursos públicos como el `master`.

## 2.4) Crear el NAT Gateway

Para que los `workers` en subredes privadas puedan salir a internet sin ser públicos, crea un `NAT Gateway`.

Pasos:

1. Reserva una Elastic IP
2. Crea el NAT Gateway dentro de la subred pública del `master`

Ejemplo:

- nombre: `airflow-nat`
- subred: `10.0.1.0/24`

### Para qué sirve

Permite que los `workers` descarguen imágenes Docker, actualizaciones o dependencias sin exponerles IP pública.

## 2.5) Crear las tablas de enrutamiento

Necesitas dos tipos de tablas:

- una pública
- una privada

### Tabla pública

Asóciala a la subred del `master`.

Debe tener:

- ruta local de la VPC
- ruta `0.0.0.0/0` apuntando al `Internet Gateway`

Ejemplo:

- nombre: `airflow-public-rt`

### Tabla privada

Asóciala a las subredes de los `workers`.

Debe tener:

- ruta local de la VPC
- ruta `0.0.0.0/0` apuntando al `NAT Gateway`

Ejemplo:

- nombre: `airflow-private-rt`

## 2.6) Crear las instancias

Recomendación mínima:

- `master`: 2 vCPU, 4 GB RAM
- `worker-1`: 2 vCPU, 4 GB RAM
- `worker-2`: 2 vCPU, 4 GB RAM
- `worker-3`: 2 vCPU, 4 GB RAM

### Nombres sugeridos

- `airflow-master`
- `airflow-worker-1`
- `airflow-worker-2`
- `airflow-worker-3`

### Sistema operativo sugerido

- Ubuntu Server 22.04 o similar

## 3) Diseño de red y flujo entre máquinas

Esta es la comunicación real del proyecto:

1. Tú entras al `master` por SSH
2. Tú abres Airflow UI en el `master`
3. El `scheduler` del `master` publica tareas en RabbitMQ
4. Los `workers` consumen esas tareas desde RabbitMQ
5. Los `workers` reportan ejecución al API server del `master`
6. Todos leen y escriben metadata en PostgreSQL externo
7. El `master` consulta el log server HTTP de cada `worker`

## 4) Security Groups en AWS

Aquí es donde normalmente se rompe el proyecto si algo queda mal.

## 4.1) Security Group del `master`

Estas reglas van en **entrada** y **salida** del SG del `master`.

### Entrada del `master`

- `22/tcp` desde tu IP pública
  Para SSH

- `5672/tcp` desde los `workers`
  Para RabbitMQ

- `8080/tcp` desde tu IP pública
  Para la UI/API de Airflow

- `8080/tcp` desde los `workers`
  Para el execution API

- `15672/tcp` desde tu IP pública
  Opcional, para la UI de RabbitMQ

### Salida del `master`

Puedes dejar `All traffic`.

Si quieres restringirla, debe salir al menos a:

- `51.222.142.204:5432`
- `10.0.2.0/24:8793`
- `10.0.3.0/24:8793`
- `10.0.4.0/24:8793`

## 4.2) Security Group de los `workers`

Puedes usar un solo SG compartido por los tres workers o uno por cada worker.

### Entrada de cada `worker`

- `22/tcp` desde tu IP pública
  Para SSH

- `8793/tcp` desde la IP privada del `master` o desde el SG del `master`
  Para served logs

### Salida de cada `worker`

Puedes dejar `All traffic`.

Si quieres restringirla, debe salir al menos a:

- `10.0.1.46:5672`
- `10.0.1.46:8080`
- `51.222.142.204:5432`

## 4.3) Reglas resumidas

### Master

Entrada:

- `22` desde tu IP
- `5672` desde `worker-1`, `worker-2`, `worker-3`
- `8080` desde tu IP
- `8080` desde `worker-1`, `worker-2`, `worker-3`
- `15672` desde tu IP

Salida:

- a `postgres:5432`
- a `workers:8793`

### Workers

Entrada:

- `22` desde tu IP
- `8793` desde `master`

Salida:

- a `master:5672`
- a `master:8080`
- a `postgres:5432`

## 5) Qué es Airflow en este proyecto

Antes de levantar contenedores, conviene entender qué hace cada componente.

### `airflow-apiserver`

Expone:

- la UI de Airflow
- la API
- el endpoint `/execution/` usado por los workers

### `airflow-scheduler`

Decide cuándo debe ejecutarse una tarea.

### `airflow-triggerer`

Maneja tareas y operaciones asíncronas que Airflow necesita.

### `airflow-dag-processor`

Procesa y serializa los DAGs.

### `rabbitmq`

Es el broker entre `scheduler` y `workers`.

### `airflow-worker`

Consume tareas de RabbitMQ y las ejecuta.

### PostgreSQL externo

Guarda:

- dags
- dag runs
- task instances
- estados
- metadata general

## 6) Cómo está configurado este proyecto

### En el `master`

El proyecto usa variables como:

```env
AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=postgresql+psycopg2://coder-ra-c6:Riwi2026**@51.222.142.204:5432/seniles_db
AIRFLOW__CELERY__RESULT_BACKEND=db+postgresql+psycopg2://coder-ra-c6:Riwi2026**@51.222.142.204:5432/seniles_db
RABBITMQ_USERNAME=airflow
RABBITMQ_PASSWORD=airflow
```

### En los `workers`

Las variables críticas son:

```env
AIRFLOW__CELERY__BROKER_URL=amqp://airflow:airflow@10.0.1.46:5672//
AIRFLOW__CORE__EXECUTION_API_SERVER_URL=http://10.0.1.46:8080/execution/
AIRFLOW__CORE__HOSTNAME_CALLABLE=airflow.utils.net.get_host_ip_address
AIRFLOW_WORKER_LOG_SERVER_PORT=8793
```

### Qué significan

- `BROKER_URL`: cómo el worker llega a RabbitMQ
- `EXECUTION_API_SERVER_URL`: cómo el worker llega al API server
- `HOSTNAME_CALLABLE`: cómo el worker anuncia un host válido para logs
- `WORKER_LOG_SERVER_PORT`: puerto donde el worker sirve logs HTTP

## 7) Preparar Docker en cada VM

Haz esto en:

- `master`
- `worker-1`
- `worker-2`
- `worker-3`

Instala:

- Docker
- Docker Compose
- Git

Verifica:

```bash
docker --version
docker compose version
git --version
```

## 8) Clonar el repositorio

En cada VM:

```bash
git clone <URL_DEL_REPO>
cd docker
```

La estructura importante es:

- `PAKD-app-airflow/master/`
- `PAKD-app-airflow/worker/`

## 9) Preparar el `master`

En la VM `master`:

```bash
cd ~/docker/PAKD-app-airflow/master
cp .env.example .env
```

Completa o verifica el `.env`.

## 9.1) Ejemplo funcional de `.env` del master

```env
FERNET_KEY=1WpSFlUK59QC8HuRdkMRsgyjtOrooWfHbGIm_XACiMY=
AIRFLOW__API_AUTH__JWT_SECRET=airflow_jwt_secret_master_worker
AIRFLOW__API_AUTH__JWT_ISSUER=airflow
AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=postgresql+psycopg2://coder-ra-c6:Riwi2026**@51.222.142.204:5432/seniles_db
AIRFLOW__CELERY__RESULT_BACKEND=db+postgresql+psycopg2://coder-ra-c6:Riwi2026**@51.222.142.204:5432/seniles_db
RABBITMQ_USERNAME=airflow
RABBITMQ_PASSWORD=airflow
_AIRFLOW_WWW_USER_USERNAME=airflow
_AIRFLOW_WWW_USER_PASSWORD=airflow
AIRFLOW_IMAGE_NAME=apache/airflow:3.2.0
AIRFLOW_UID=50000
AIRFLOW_PROJ_DIR=.
AIRFLOW__CORE__LOAD_EXAMPLES=false
AIRFLOW_MASTER_MEM_LIMIT=1g
AIRFLOW_MASTER_CPUS=1.0
RABBITMQ_MEM_LIMIT=512m
RABBITMQ_CPUS=0.50
AIRFLOW_INIT_MEM_LIMIT=1g
AIRFLOW_INIT_CPUS=1.0
AIRFLOW_API_PORT=8080
RABBITMQ_PORT=5672
RABBITMQ_MANAGEMENT_PORT=15672
```

## 10) Levantar el `master`

En la VM `master`:

```bash
cd ~/docker/PAKD-app-airflow/master
sudo docker compose up airflow-init
sudo docker compose up -d
```

## 10.1) Validar el `master`

```bash
cd ~/docker/PAKD-app-airflow/master
sudo docker compose ps
curl http://localhost:8080/api/v2/monitor/health
```

Debes ver:

- `airflow-apiserver`
- `airflow-scheduler`
- `airflow-triggerer`
- `airflow-dag-processor`
- `rabbitmq`

## 11) Preparar cada `worker`

Repite este proceso en:

- `worker-1`
- `worker-2`
- `worker-3`

En cada VM:

```bash
cd ~/docker/PAKD-app-airflow/worker
cp .env.example .env
```

## 11.1) Ejemplo funcional de `.env` para cada worker

```env
FERNET_KEY=1WpSFlUK59QC8HuRdkMRsgyjtOrooWfHbGIm_XACiMY=
AIRFLOW__API_AUTH__JWT_SECRET=airflow_jwt_secret_master_worker
AIRFLOW__API_AUTH__JWT_ISSUER=airflow
AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=postgresql+psycopg2://coder-ra-c6:Riwi2026**@51.222.142.204:5432/seniles_db
AIRFLOW__CELERY__RESULT_BACKEND=db+postgresql+psycopg2://coder-ra-c6:Riwi2026**@51.222.142.204:5432/seniles_db
AIRFLOW__CELERY__BROKER_URL=amqp://airflow:airflow@10.0.1.46:5672//
AIRFLOW__CORE__EXECUTION_API_SERVER_URL=http://10.0.1.46:8080/execution/
AIRFLOW__CORE__HOSTNAME_CALLABLE=airflow.utils.net.get_host_ip_address
AIRFLOW_WORKER_LOG_SERVER_PORT=8793
AIRFLOW_IMAGE_NAME=apache/airflow:3.2.0
AIRFLOW_UID=50000
AIRFLOW_PROJ_DIR=.
AIRFLOW__CORE__LOAD_EXAMPLES=false
AIRFLOW_WORKER_MEM_LIMIT=1g
AIRFLOW_WORKER_CPUS=1.0
AIRFLOW__CELERY__WORKER_CONCURRENCY=2
AIRFLOW__CELERY__WORKER_PREFETCH_MULTIPLIER=1
AIRFLOW__CELERY__WORKER_MAX_TASKS_PER_CHILD=20
```

## 11.2) Carpetas necesarias en cada worker

Antes de levantar el contenedor:

```bash
cd ~/docker/PAKD-app-airflow/worker
sudo mkdir -p config logs plugins dags
sudo chown -R 50000:0 config logs plugins dags
sudo chmod -R 775 config logs plugins dags
```

Esto evita errores de permisos como:

- `Permission denied: /opt/airflow/config/airflow.cfg`

## 12) Levantar cada worker

Haz esto en cada `worker`:

```bash
cd ~/docker/PAKD-app-airflow/worker
sudo docker compose up -d
```

## 12.1) Validar cada worker

```bash
cd ~/docker/PAKD-app-airflow/worker
sudo docker compose ps
sudo docker compose logs airflow-worker --tail=100
```

Busca señales como:

- `Connected to amqp://...`
- `celery@... ready`

## 13) Pruebas de red que debes hacer

## 13.1) Desde cada worker

```bash
nc -vz 10.0.1.46 5672
nc -vz 10.0.1.46 8080
nc -vz 51.222.142.204 5432
```

## 13.2) Desde el master

Prueba cada worker:

```bash
nc -vz 10.0.2.142 8793
nc -vz 10.0.3.142 8793
nc -vz 10.0.4.142 8793
```

Usa las IP reales de tus workers si cambian.

## 14) Cómo corre una tarea en este proyecto

Cuando disparas un DAG:

1. El `scheduler` en el `master` detecta la tarea
2. La publica en RabbitMQ
3. Un `worker` libre la consume
4. Ese `worker` ejecuta el operador
5. El resultado se guarda en PostgreSQL
6. El `master` consulta el estado
7. La UI muestra el resultado y, si puede, también los logs

## 15) Cómo preparar el primer DAG

El DAG de prueba es:

- `test_worker_dag`

Debe existir:

- en `master/dags/`
- en `worker/dags/`

Si no usas almacenamiento compartido, sincroniza ese archivo manualmente en los tres workers.

## 16) Cómo lanzar las primeras tareas

En la VM `master`:

```bash
cd ~/docker/PAKD-app-airflow/master
sudo docker compose exec airflow-scheduler airflow dags reserialize
sudo docker compose exec airflow-scheduler airflow dags unpause test_worker_dag
sudo docker compose exec airflow-scheduler airflow dags trigger test_worker_dag
```

## 16.1) Ver ejecuciones

```bash
sudo docker compose exec airflow-scheduler airflow dags list-runs test_worker_dag
```

## 16.2) Ver el estado de cada tarea del run

```bash
sudo docker compose exec airflow-scheduler airflow tasks states-for-dag-run test_worker_dag <RUN_ID>
```

## 17) Cómo validar que el worker ejecutó la tarea

En el worker donde cayó la tarea:

```bash
cd ~/docker/PAKD-app-airflow/worker
sudo docker compose logs airflow-worker --tail=200
```

Debes ver algo como:

- `Task ... received`
- `Executing workload in Celery`
- `Task finished`
- `final_state=success`

## 18) Cómo ver logs

## 18.1) Desde la UI de Airflow

Abre:

```text
http://IP_PUBLICA_DEL_MASTER:8080
```

Credenciales actuales:

- usuario: `airflow`
- contraseña: `airflow`

Activa y lanza el DAG desde la UI.

## 18.2) Directo en el worker

```bash
cd ~/docker/PAKD-app-airflow/worker
find logs -type f | sort | tail -n 10
tail -n 100 "$(find logs -type f | sort | tail -n 1)"
```

## 19) Cómo abrir RabbitMQ UI

En el navegador:

```text
http://IP_PUBLICA_DEL_MASTER:15672
```

Credenciales actuales:

- usuario: `airflow`
- contraseña: `airflow`

## 20) Problemas comunes

### El worker reinicia

Normalmente es por permisos en carpetas montadas.

### La tarea se queda en `queued`

Revisa:

- RabbitMQ
- scheduler
- conectividad worker -> master

### La UI no puede mostrar logs

Revisa:

- puerto `8793`
- SG del worker
- `AIRFLOW__CORE__HOSTNAME_CALLABLE`

### Airflow muestra ejemplos viejos rotos

Limpia DAGs `example_*` serializados y vuelve a correr:

```bash
sudo docker compose exec airflow-scheduler airflow dags reserialize
```

## 21) Resumen operativo final

1. Creas VPC, subredes, route tables, IGW y NAT
2. Levantas 1 `master` y 3 `workers`
3. Configuras Security Groups correctamente
4. Instalas Docker y clonas el repo
5. Levantas el `master`
6. Levantas los 3 `workers`
7. Verificas conectividad
8. Cargas y disparas el DAG
9. Confirmas en logs y UI que el worker ejecuta correctamente

## 22) Documentos relacionados

- `docs/instrucciones-levantamiento-master-worker.md`
- `docs/variables-de-conexion-airflow.md`
- `docs/airflow-master-worker-separation.md`
- `docs/guia-completa-aws-airflow-master-worker.md`
- `docs/cambios-realizados-vms-diferentes.md`
