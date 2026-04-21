# Airflow Master/Worker en VMs diferentes

Este repositorio quedó preparado para desplegar Airflow con:

- una VM `master`
- una VM `worker`
- RabbitMQ en la VM `master`
- una metadata DB accesible desde ambas VMs
- secretos definidos por archivos `.env` locales

## Documentación principal

- [Flujo completo del proyecto: AWS + Airflow + Docker + Master + 3 Workers](./PAKD-app-airflow/docs/flujo-completo-proyecto-master-worker.md)
- [Instrucciones para levantar Airflow en VMs diferentes](./PAKD-app-airflow/docs/instrucciones-levantamiento-master-worker.md)
- [Variables de conexión de Airflow](./PAKD-app-airflow/docs/variables-de-conexion-airflow.md)
- [Separación Master y Worker en VMs diferentes](./PAKD-app-airflow/docs/airflow-master-worker-separation.md)
- [Cambios realizados para despliegue en VMs diferentes](./PAKD-app-airflow/docs/cambios-realizados-vms-diferentes.md)

## Archivos clave

- `PAKD-app-airflow/master/docker-compose.yaml`
- `PAKD-app-airflow/worker/docker-compose.yaml`
- `PAKD-app-airflow/master/.env.example`
- `PAKD-app-airflow/worker/.env.example`

## Resumen de arquitectura

- el `master` expone RabbitMQ y el API server de Airflow
- el `worker` consume tareas por `AIRFLOW__CELERY__BROKER_URL`
- el `worker` reporta ejecuciones al `master` por `AIRFLOW__CORE__EXECUTION_API_SERVER_URL`
- ambos usan el mismo `FERNET_KEY`, el mismo `JWT_SECRET` y la misma metadata DB

## Nota de seguridad

No guardes credenciales reales en archivos versionados. Copia `.env.example` a `.env` en cada VM y completa los valores reales allí.
