# Guía completa de despliegue: AWS + Airflow + Docker + Master/Worker

Esta guía recupera el paso a paso detallado de la documentación anterior, pero actualizado para la configuración real del proyecto actual.

El objetivo es que puedas seguir una sola guía de principio a fin para desplegar Airflow con:

- una VM `master`
- una VM `worker`
- RabbitMQ en la VM `master`
- una base PostgreSQL compartida
- Airflow 3.2.0

## 1) Qué estamos construyendo

La arquitectura separa Airflow en dos roles:

- `master`: coordina, agenda y expone la API/UI
- `worker`: ejecuta las tareas

En el estado actual del proyecto:

- el `master` contiene `rabbitmq`, `airflow-apiserver`, `airflow-scheduler`, `airflow-triggerer`, `airflow-dag-processor` y `airflow-init`
- el `worker` contiene solo `airflow-worker`
- ambos comparten la misma base de datos de metadata
- ambos usan la misma `FERNET_KEY`
- ambos usan el mismo `AIRFLOW__API_AUTH__JWT_SECRET`

Importante:

- el proyecto ya no usa un `postgres` local en el `master`
- el `worker` ya no depende de nombres Docker como `rabbitmq` o `airflow-apiserver`
- cuando las VMs están separadas, el `worker` debe conectarse al `master` por IP o DNS real

## 2) Para qué sirve cada parte

### `airflow-scheduler`

Revisa los DAGs y decide cuándo una tarea debe ejecutarse.

### `airflow-worker`

Recibe tareas desde Celery y las ejecuta realmente.

### `rabbitmq`

Es el broker de mensajes entre `scheduler` y `worker`.

En otras palabras:

- el `scheduler` publica tareas en RabbitMQ
- el `worker` toma esas tareas
- el `worker` las ejecuta

### `airflow-apiserver`

Expone la API y la interfaz web de Airflow.

En esta arquitectura también es el endpoint que usa el `worker` por:

```env
AIRFLOW__CORE__EXECUTION_API_SERVER_URL=http://<master_host>:8080/execution/
```

### PostgreSQL

Guarda la metadata de Airflow:

- DAG runs
- task instances
- conexiones
- estados
- usuarios

## 3) Por qué separar `master` y `worker`

Separarlos tiene estas ventajas:

- el `master` queda enfocado en coordinación
- el `worker` queda enfocado en ejecución
- puedes escalar agregando más workers
- reduces el riesgo de que una tarea pesada afecte al scheduler
- se parece más a un despliegue real de producción

## 4) Arquitectura recomendada en AWS

La forma recomendada es:

- una VPC
- una EC2 para `master`
- una EC2 para `worker`
- conectividad privada entre ambas

Ejemplo simple:

- `master`: `10.0.1.46`
- `worker-1`: `10.0.2.142`

## 5) Infraestructura mínima recomendada

### Red

- VPC, por ejemplo `10.0.0.0/16`
- subred del `master`, por ejemplo `10.0.1.0/24`
- subred del `worker`, por ejemplo `10.0.2.0/24`

### Tamaño de máquinas

Recomendación práctica:

- `master`: 2 vCPU y 4 GB RAM o más
- `worker`: según la carga, pero idealmente 2 vCPU y 4 GB RAM o más

Si el presupuesto es bajo puede arrancar con menos, pero Airflow es sensible a memoria y disco.

## 6) Seguridad y puertos

Para que todo funcione, el `worker` debe poder hablar con el `master`.

Puertos importantes en el `master`:

- `22/tcp`: SSH
- `5672/tcp`: RabbitMQ broker
- `15672/tcp`: RabbitMQ Management, opcional
- `8080/tcp`: Airflow API/UI

Recomendación:

- abre `22` solo desde tu IP administrativa
- abre `5672` solo desde la VM o Security Group del `worker`
- abre `8080` solo desde tu IP o desde la red privada donde lo necesites
- no abras `5672`, `15672` ni `8080` a todo internet

## 7) Requisitos previos en cada VM

Instala en `master` y `worker`:

- Docker
- Docker Compose o Docker Compose Plugin
- Git

Verifica con:

```bash
docker --version
docker compose version
docker-compose --version
git --version
```

Usa `docker compose` si tu máquina tiene Compose v2.
Usa `docker-compose` si tu máquina todavía usa Compose v1.

## 8) Clonar el proyecto

En cada máquina:

```bash
git clone <URL_DEL_REPOSITORIO>
cd docker
```

La estructura importante es:

- `PAKD-app-airflow/master/`
- `PAKD-app-airflow/worker/`
- `PAKD-app-airflow/docs/`

## 9) Configuración actual real del proyecto

### Qué cambió frente a la guía vieja

Antes la documentación asumía varias cosas que ya no aplican.

Ahora debes tener presente esto:

- los secretos ya no van hardcodeados en `docker-compose.yaml`
- ahora se usan archivos `.env`
- el `worker` necesita estas dos variables reales:

```env
AIRFLOW__CELERY__BROKER_URL=amqp://<rabbit_user>:<rabbit_password>@<master_host>:5672//
AIRFLOW__CORE__EXECUTION_API_SERVER_URL=http://<master_host>:8080/execution/
```

- el `master` ya no levanta un `postgres` interno para Airflow
- la metadata DB es externa/compartida

## 10) Preparar el `master`

En la VM `master` entra a:

```bash
cd ~/docker/PAKD-app-airflow/master
```

Si aún no lo has hecho:

```bash
cp .env.example .env
```

## 11) Configurar el `.env` del `master`

Un `.env` funcional para el proyecto actual debe incluir al menos:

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

### Para qué sirve cada grupo

- `FERNET_KEY`: cifra información sensible y debe ser igual en `master` y `worker`
- `AIRFLOW__API_AUTH__JWT_SECRET`: debe ser igual en `master` y `worker`
- `AIRFLOW__DATABASE__SQL_ALCHEMY_CONN`: conexión principal a la metadata DB
- `AIRFLOW__CELERY__RESULT_BACKEND`: backend de resultados de Celery
- `RABBITMQ_USERNAME` y `RABBITMQ_PASSWORD`: credenciales del broker interno del `master`
- `_AIRFLOW_WWW_USER_USERNAME` y `_AIRFLOW_WWW_USER_PASSWORD`: usuario inicial del panel web
- variables `*_MEM_LIMIT` y `*_CPUS`: limitan recursos

## 12) Qué expone el `master`

En el `master`, el compose publica:

- `5672:5672` para RabbitMQ
- `15672:15672` para RabbitMQ Management
- `8080:8080` para Airflow API/UI

Eso es lo que permite que un `worker` remoto pueda conectarse.

## 13) Levantar el `master`

Desde la carpeta del `master`:

```bash
cd ~/docker/PAKD-app-airflow/master
docker compose up airflow-init
docker compose up -d
```

Si tu VM usa Compose v1:

```bash
docker-compose up airflow-init
docker-compose up -d
```

## 14) Validar el `master`

Revisa contenedores:

```bash
docker compose ps
```

Debes ver levantados:

- `airflow-apiserver`
- `airflow-scheduler`
- `airflow-triggerer`
- `airflow-dag-processor`
- `rabbitmq`

Revisa la API:

```bash
curl http://localhost:8080/api/v2/monitor/health
```

Si quieres revisar logs:

```bash
docker compose logs airflow-apiserver --tail=100
docker compose logs airflow-scheduler --tail=100
docker compose logs rabbitmq --tail=100
```

## 15) Preparar el `worker`

En la VM `worker` entra a:

```bash
cd ~/docker/PAKD-app-airflow/worker
```

Si aún no lo has hecho:

```bash
cp .env.example .env
```

## 16) Configurar el `.env` del `worker`

En VMs diferentes, el `worker` debe apuntar a la IP o DNS real del `master`.

Para el estado actual del proyecto, el `.env` del `worker` quedó así:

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

### Por qué esas variables son críticas

- `AIRFLOW__CELERY__BROKER_URL`: el `worker` llega al RabbitMQ del `master`
- `AIRFLOW__CORE__EXECUTION_API_SERVER_URL`: el `worker` reporta ejecución al API server del `master`
- `AIRFLOW__CORE__HOSTNAME_CALLABLE`: obliga a Airflow a publicar una IP válida del `worker` para que la UI pueda pedir logs
- `AIRFLOW_WORKER_LOG_SERVER_PORT`: define el puerto donde el `worker` sirve logs HTTP al `master`

Correcto para VMs diferentes:

```env
AIRFLOW__CELERY__BROKER_URL=amqp://airflow:airflow@10.0.1.46:5672//
AIRFLOW__CORE__EXECUTION_API_SERVER_URL=http://10.0.1.46:8080/execution/
AIRFLOW__CORE__HOSTNAME_CALLABLE=airflow.utils.net.get_host_ip_address
AIRFLOW_WORKER_LOG_SERVER_PORT=8793
```

Incorrecto para VMs diferentes:

```env
AIRFLOW__CELERY__BROKER_URL=amqp://airflow:airflow@rabbitmq:5672//
AIRFLOW__CORE__EXECUTION_API_SERVER_URL=http://airflow-apiserver:8080/execution/
```

## 17) Verificar conectividad antes de levantar el `worker`

Desde la VM `worker` prueba:

```bash
nc -vz 10.0.1.46 5672
nc -vz 10.0.1.46 8080
nc -vz 51.222.142.204 5432
```

Si cualquiera falla:

- revisa Security Groups
- revisa reglas de firewall
- revisa rutas entre subredes
- confirma que RabbitMQ y Airflow API ya estén levantados en el `master`

Si quieres ver logs desde la UI del `master`, además debes abrir en la VM `worker`:

- `8793/tcp` accesible desde la IP privada del `master`

Y desde la VM `master` puedes validar:

```bash
nc -vz 10.0.2.142 8793
```

## 18) Levantar el `worker`

Desde la carpeta del `worker`:

```bash
cd ~/docker/PAKD-app-airflow/worker
docker compose up -d
```

Si tu máquina usa Compose v1:

```bash
docker-compose up -d
```

## 19) Validar el `worker`

Revisa estado:

```bash
docker compose ps
```

Revisa logs:

```bash
docker compose logs airflow-worker --tail=100
```

Lo esperado es que el `worker` quede levantado y registrado en Celery sin errores de conexión al broker o al execution API.

## 20) Cómo validar que el `worker` realmente ejecuta tareas

El proyecto incluye un DAG de prueba:

- `PAKD-app-airflow/master/dags/test_worker_dag.py`
- `PAKD-app-airflow/worker/dags/test_worker_dag.py`

Ese DAG imprime:

- hostname
- fecha
- usuario

Pasos recomendados:

1. Entra a la UI de Airflow en `http://<ip_o_dns_publico_del_master>:8080`
2. Activa `test_worker_dag`
3. Lanza el DAG manualmente
4. Revisa los logs de la tarea
5. Confirma que el hostname mostrado corresponda al contenedor del `worker`

También puedes mirar el log del contenedor:

```bash
docker compose logs airflow-worker --tail=200
```

## 21) Problemas comunes y cómo reconocerlos

### El `worker` no conecta con RabbitMQ

Síntomas:

- errores de conexión AMQP
- reconexiones constantes en logs

Qué revisar:

- `AIRFLOW__CELERY__BROKER_URL`
- puerto `5672`
- usuario y contraseña de RabbitMQ
- conectividad `worker -> master`

### El `worker` no puede reportar al API server

Síntomas:

- errores HTTP hacia `/execution/`
- tareas que no actualizan estado correctamente

Qué revisar:

- `AIRFLOW__CORE__EXECUTION_API_SERVER_URL`
- puerto `8080`
- que `airflow-apiserver` esté healthy

### La UI no puede mostrar logs y aparece `http://:8793/...`

Síntomas:

- la tarea corre, pero la UI muestra `Could not read served logs`
- aparece una URL inválida como `http://:8793/log/...`

Qué revisar:

- `AIRFLOW__CORE__HOSTNAME_CALLABLE=airflow.utils.net.get_host_ip_address`
- `AIRFLOW_WORKER_LOG_SERVER_PORT=8793`
- que el puerto `8793` esté publicado en el `worker`
- que el `master` pueda conectarse al `worker` por `8793/tcp`

### La metadata DB no responde

Síntomas:

- errores de SQLAlchemy
- fallos de arranque en `scheduler` o `worker`

Qué revisar:

- `AIRFLOW__DATABASE__SQL_ALCHEMY_CONN`
- `AIRFLOW__CELERY__RESULT_BACKEND`
- conectividad a `51.222.142.204:5432`

### El DAG no aparece o no corre como esperas

Qué revisar:

- que el DAG exista en ambas VMs si no compartes almacenamiento
- permisos en carpetas `dags`, `logs`, `config`, `plugins`
- que `AIRFLOW_UID=50000` esté bien aplicado

## 22) Qué ya no debes hacer

- no hardcodear secretos en `docker-compose.yaml`
- no usar `rabbitmq` como hostname del broker desde el `worker`
- no usar `airflow-apiserver` como hostname desde el `worker`
- no asumir que una red Docker se comparte entre VMs
- no seguir la parte vieja donde el `master` levantaba un `postgres` local para Airflow

## 23) Resumen final

Con la configuración actual:

- el `master` coordina y expone API/UI
- el `worker` ejecuta tareas desde otra VM
- ambos comparten metadata DB
- la comunicación entre VMs ocurre por IP privada o DNS real

Si quieres una versión más corta, usa:

- [instrucciones-levantamiento-master-worker.md](./instrucciones-levantamiento-master-worker.md)

Si quieres ver exactamente qué se corrigió respecto a la versión anterior, revisa:

- [cambios-realizados-vms-diferentes.md](./cambios-realizados-vms-diferentes.md)
