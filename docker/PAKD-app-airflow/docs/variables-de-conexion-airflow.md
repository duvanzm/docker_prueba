# Variables de conexión de Airflow

Este documento resume qué variables usa ahora el proyecto y para qué sirve cada una en despliegues con `master` y `worker` en VMs diferentes.

## Variables compartidas entre master y worker

```env
FERNET_KEY=<shared_fernet_key>
AIRFLOW__API_AUTH__JWT_SECRET=<shared_jwt_secret>
AIRFLOW__API_AUTH__JWT_ISSUER=airflow
AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=postgresql+psycopg2://<db_user>:<db_password>@<db_host>:5432/<db_name>
AIRFLOW__CELERY__RESULT_BACKEND=db+postgresql+psycopg2://<db_user>:<db_password>@<db_host>:5432/<db_name>
AIRFLOW_IMAGE_NAME=apache/airflow:3.2.0
AIRFLOW_UID=50000
AIRFLOW_PROJ_DIR=.
```

## Para qué sirve cada una

- `FERNET_KEY`: cifra valores sensibles almacenados por Airflow; debe ser idéntica en ambas VMs
- `AIRFLOW__API_AUTH__JWT_SECRET`: firma tokens usados por el API server; debe ser idéntica en ambas VMs
- `AIRFLOW__DATABASE__SQL_ALCHEMY_CONN`: conexión principal a la metadata DB
- `AIRFLOW__CELERY__RESULT_BACKEND`: backend donde Celery guarda estados y resultados
- `AIRFLOW_IMAGE_NAME`: versión de Airflow usada por los contenedores
- `AIRFLOW_UID`: UID que evita problemas de permisos en volúmenes
- `AIRFLOW_PROJ_DIR`: ruta base para `dags`, `logs`, `config` y `plugins`

## Variables del master

```env
RABBITMQ_USERNAME=<rabbitmq_user>
RABBITMQ_PASSWORD=<rabbitmq_password>
_AIRFLOW_WWW_USER_USERNAME=<airflow_admin_user>
_AIRFLOW_WWW_USER_PASSWORD=<airflow_admin_password>
AIRFLOW_API_PORT=8080
RABBITMQ_PORT=5672
RABBITMQ_MANAGEMENT_PORT=15672
```

- `RABBITMQ_USERNAME` y `RABBITMQ_PASSWORD`: credenciales del broker interno del `master`
- `_AIRFLOW_WWW_USER_USERNAME` y `_AIRFLOW_WWW_USER_PASSWORD`: usuario administrador inicial de Airflow
- `AIRFLOW_API_PORT`: puerto publicado del `airflow-apiserver`
- `RABBITMQ_PORT`: puerto publicado del broker
- `RABBITMQ_MANAGEMENT_PORT`: puerto publicado para la consola de RabbitMQ

## Variables del worker

```env
AIRFLOW__CELERY__BROKER_URL=amqp://<rabbit_user>:<rabbit_password>@<master_host>:5672//
AIRFLOW__CORE__EXECUTION_API_SERVER_URL=http://<master_host>:8080/execution/
AIRFLOW__CORE__HOSTNAME_CALLABLE=airflow.utils.net.get_host_ip_address
AIRFLOW_WORKER_LOG_SERVER_PORT=8793
AIRFLOW_WORKER_MEM_LIMIT=1g
AIRFLOW_WORKER_CPUS=1.0
AIRFLOW__CELERY__WORKER_CONCURRENCY=2
AIRFLOW__CELERY__WORKER_PREFETCH_MULTIPLIER=1
AIRFLOW__CELERY__WORKER_MAX_TASKS_PER_CHILD=20
```

- `AIRFLOW__CELERY__BROKER_URL`: cómo el `worker` llega al RabbitMQ del `master`
- `AIRFLOW__CORE__EXECUTION_API_SERVER_URL`: URL del API server del `master`
- `AIRFLOW__CORE__HOSTNAME_CALLABLE`: hace que Airflow publique una IP válida del `worker` para los served logs
- `AIRFLOW_WORKER_LOG_SERVER_PORT`: puerto local donde el `worker` sirve logs al `master`
- `AIRFLOW_WORKER_MEM_LIMIT`: memoria máxima del contenedor worker
- `AIRFLOW_WORKER_CPUS`: límite de CPU del worker
- `AIRFLOW__CELERY__WORKER_CONCURRENCY`: tareas simultáneas del worker
- `AIRFLOW__CELERY__WORKER_PREFETCH_MULTIPLIER`: cuántas tareas reserva por proceso
- `AIRFLOW__CELERY__WORKER_MAX_TASKS_PER_CHILD`: recicla procesos hijos para evitar crecimiento de memoria

## Reglas importantes

- `master` y `worker` no deben llevar secretos en archivos versionados
- `master` y `worker` deben apuntar a la misma metadata DB
- el `worker` no debe usar hostnames Docker del `master`
- en VMs diferentes, usa IP privada o DNS real del `master`
- el puerto `8793/tcp` del `worker` debe ser accesible desde el `master` si quieres ver logs en la UI
