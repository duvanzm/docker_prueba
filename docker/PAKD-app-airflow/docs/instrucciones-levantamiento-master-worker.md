# Instrucciones para levantar Airflow en VMs diferentes

Esta guía deja el proyecto listo para una arquitectura con:

- una VM `master`
- una VM `worker`
- una base de datos PostgreSQL accesible desde ambas VMs
- RabbitMQ y la API de Airflow expuestos desde la VM `master`

## 1) Qué cambió en el proyecto

Se corrigieron estos puntos:

- se eliminaron credenciales y secretos hardcodeados del código versionado
- se agregaron archivos `.env.example` en `master/` y `worker/`
- el `worker` ahora usa `AIRFLOW__CORE__EXECUTION_API_SERVER_URL` por variable de entorno
- el `worker` ya no depende de nombres Docker como `airflow-apiserver` o `rabbitmq`
- el `master` dejó de declarar un `postgres` local que no estaba siendo usado por Airflow
- la red del `master` pasó a ser local `bridge` y ya no `external`, porque entre VMs esa red no se comparte

## 2) Archivos importantes

- `PAKD-app-airflow/master/docker-compose.yaml`
- `PAKD-app-airflow/worker/docker-compose.yaml`
- `PAKD-app-airflow/master/.env.example`
- `PAKD-app-airflow/worker/.env.example`

## 3) Preparar el `.env` del master

En la VM `master`:

```bash
cd ~/docker/PAKD-app-airflow/master
cp .env.example .env
```

Variables obligatorias:

```env
FERNET_KEY=<misma_clave_en_master_y_worker>
AIRFLOW__API_AUTH__JWT_SECRET=<mismo_jwt_secret_en_master_y_worker>
AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=postgresql+psycopg2://<db_user>:<db_password>@<db_host>:5432/<db_name>
AIRFLOW__CELERY__RESULT_BACKEND=db+postgresql+psycopg2://<db_user>:<db_password>@<db_host>:5432/<db_name>
RABBITMQ_USERNAME=<usuario_rabbitmq>
RABBITMQ_PASSWORD=<password_rabbitmq>
_AIRFLOW_WWW_USER_USERNAME=<usuario_airflow>
_AIRFLOW_WWW_USER_PASSWORD=<password_airflow>
```

Notas:

- `FERNET_KEY` debe ser exactamente la misma en ambas VMs
- `AIRFLOW__API_AUTH__JWT_SECRET` también debe ser idéntica en ambas VMs
- la base de datos debe ser alcanzable desde `master` y `worker`
- `AIRFLOW__CELERY__RESULT_BACKEND` debe apuntar a la misma base

## 4) Preparar el `.env` del worker

En la VM `worker`:

```bash
cd ~/docker/PAKD-app-airflow/worker
cp .env.example .env
```

Variables obligatorias:

```env
FERNET_KEY=<misma_clave_en_master_y_worker>
AIRFLOW__API_AUTH__JWT_SECRET=<mismo_jwt_secret_en_master_y_worker>
AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=postgresql+psycopg2://<db_user>:<db_password>@<db_host>:5432/<db_name>
AIRFLOW__CELERY__RESULT_BACKEND=db+postgresql+psycopg2://<db_user>:<db_password>@<db_host>:5432/<db_name>
AIRFLOW__CELERY__BROKER_URL=amqp://<rabbit_user>:<rabbit_password>@<ip_o_dns_del_master>:5672//
AIRFLOW__CORE__EXECUTION_API_SERVER_URL=http://<ip_o_dns_del_master>:8080/execution/
```

Las dos variables nuevas para VMs diferentes son clave:

- `AIRFLOW__CELERY__BROKER_URL`: el `worker` consume tareas desde RabbitMQ del `master`
- `AIRFLOW__CORE__EXECUTION_API_SERVER_URL`: el `worker` reporta ejecución al API server del `master`

## 5) Puertos que debe exponer el master

Debes permitir al menos:

- `5672/tcp` para RabbitMQ
- `8080/tcp` para Airflow API/UI

Opcional:

- `15672/tcp` para RabbitMQ Management

Recomendación:

- abre `5672` y `8080` solo hacia la IP privada o Security Group del `worker`
- no expongas esos puertos a internet completo si no es necesario

## 6) Levantar el master

```bash
cd ~/docker/PAKD-app-airflow/master
docker compose up airflow-init
docker compose up -d
```

Validación:

```bash
docker compose ps
curl http://localhost:8080/api/v2/monitor/health
```

## 7) Levantar el worker

```bash
cd ~/docker/PAKD-app-airflow/worker
docker compose up -d
```

Validación:

```bash
docker compose ps
docker compose logs airflow-worker --tail=100
```

## 8) Comprobaciones de red desde la VM worker

```bash
nc -vz <ip_o_dns_del_master> 5672
nc -vz <ip_o_dns_del_master> 8080
```

## 9) Qué ya no debes hacer

- no hardcodear credenciales en `docker-compose.yaml`
- no usar `http://airflow-apiserver:8080/execution/` en el `worker` cuando corre en otra VM
- no asumir que una red Docker se comparte entre hosts distintos
- no mantener un `postgres` local en el `master` si Airflow realmente usa una base externa
