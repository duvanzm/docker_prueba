# Separación Master y Worker en VMs diferentes

La separación correcta para este proyecto quedó así:

## Master

La VM `master` ejecuta:

- `rabbitmq`
- `airflow-apiserver`
- `airflow-scheduler`
- `airflow-triggerer`
- `airflow-dag-processor`
- `airflow-init`

El `master` ya no declara un `postgres` local dentro del compose porque el proyecto quedó orientado a una base de datos accesible externamente desde ambas VMs.

## Worker

La VM `worker` ejecuta solo:

- `airflow-worker`

## Qué se comparte entre ambas VMs

- la misma versión de Airflow
- el mismo `FERNET_KEY`
- el mismo `AIRFLOW__API_AUTH__JWT_SECRET`
- la misma metadata DB
- el mismo backend de resultados

## Qué cambia entre ambas VMs

- el `master` usa `rabbitmq` como hostname interno dentro de su propio compose
- el `worker` usa la IP o DNS real del `master`
- cada VM tiene su propia red Docker local

## Regla de conectividad

En VMs diferentes, el `worker` debe conectarse por red a:

- `amqp://<master-host>:5672//`
- `http://<master-host>:8080/execution/`

No debe depender de:

- `rabbitmq`
- `airflow-apiserver`
- redes Docker `external` compartidas entre hosts

## Archivos de referencia

- `PAKD-app-airflow/master/.env.example`
- `PAKD-app-airflow/worker/.env.example`
- `PAKD-app-airflow/docs/instrucciones-levantamiento-master-worker.md`
- `PAKD-app-airflow/docs/variables-de-conexion-airflow.md`
