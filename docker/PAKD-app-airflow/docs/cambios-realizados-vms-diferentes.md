# Cambios realizados para despliegue en VMs diferentes

Este documento resume exactamente qué se corrigió en el repo.

## 1) Seguridad

Se eliminaron del código versionado:

- credenciales de PostgreSQL hardcodeadas
- contraseñas por defecto de Airflow en la configuración
- `JWT_SECRET` débil por defecto
- referencias a una `FERNET_KEY` real en ejemplos de configuración

Se agregaron:

- `master/.env.example`
- `worker/.env.example`

Con esto, las credenciales ahora viven en `.env` locales y no en el repositorio.

## 2) Conectividad entre VMs

Se corrigió el `worker` para que ya no dependa de nombres Docker del `master`.

Antes:

- `AIRFLOW__CORE__EXECUTION_API_SERVER_URL` apuntaba a `http://airflow-apiserver:8080/execution/`
- eso solo funciona dentro de una red Docker local donde exista ese servicio

Ahora:

- `AIRFLOW__CORE__EXECUTION_API_SERVER_URL` es obligatoria por `.env`
- `AIRFLOW__CELERY__BROKER_URL` también es obligatoria por `.env`
- ambas deben apuntar a la IP o DNS real de la VM `master`

## 3) Compose del master

Se cambió:

- la red `airflow-net` pasó de `external: true` a `driver: bridge`
- `rabbitmq` publica puertos configurables por variables
- las credenciales de RabbitMQ se leen desde `.env`
- las credenciales del usuario admin de Airflow se leen desde `.env`

Se eliminó:

- el servicio `postgres` local que no estaba siendo usado por Airflow

## 4) Compose del worker

Se cambió:

- metadata DB y result backend ahora son obligatorios por variables
- `FERNET_KEY` y `JWT_SECRET` ahora son obligatorios por variables
- el endpoint del execution API ya no está fijo en el compose
- `LOAD_EXAMPLES` ahora queda desactivado por defecto

## 5) Documentación

Se reescribieron estos documentos:

- `docs/instrucciones-levantamiento-master-worker.md`
- `docs/variables-de-conexion-airflow.md`
- `docs/airflow-master-worker-separation.md`

Y se agregó este documento como bitácora de cambios.
