# IaC (A)

Definición declarativa del servicio IoT en `iac/rack-monitor.yaml` (manifiesto de aplicación con su configuración):

- **ConfigMap** `servicio-iot-config`: variable `UMBRAL_C`.
- **Deployment** `servicio-iot`: imagen `servicio-iot:1.0.0`, puerto 8000, `readinessProbe` en `/health` y límites de recursos.
- **Service** `servicio-iot`: expone el puerto 8000.

El umbral se define en `.env` (`UMBRAL_C=30`, según `CONTRATO.md`). La IaC debe coincidir con `.env.example`, y el validador lo comprueba.

## Cómo validarla

Se valida sin clúster:

    pip install pyyaml
    python iac/validar_iac.py

El script comprueba que existan los tres recursos, que `UMBRAL_C` coincida con `.env.example`, que la imagen tenga etiqueta fija, que haya límites de recursos y `readinessProbe`, y que el puerto sea 8000. Sale con código 1 si algo falla.

También se ejecuta en el pipeline (`.github/workflows/ci.yml`, paso "Validar IaC") y con `make validate-iac`.