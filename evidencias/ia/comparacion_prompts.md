# Comparación de prompts

Modelo: `openai/gpt-4o-mini`

## Resumen

| Entrada | v1 zero-shot (válido / correcto) | v2 few-shot (válido / correcto) |
|---|---|---|
| Normal | sí / sí | sí / sí |
| Temperatura mal dicha | sí / sí | sí / sí |
| Sin equipo | no / sí | no / sí |
| Temperatura con coma | sí / sí | sí / sí |
| Dato ambiguo | sí / sí | sí / sí |
| Equipo con formato raro | sí / sí | sí / sí |

- v1_zero_shot: 5/6 válidas, 6/6 con valores correctos
- v2_few_shot: 5/6 válidas, 6/6 con valores correctos

## Entrada: Normal

> El rack RACK-01 llegó a 31,2 grados

Esperado: equipo `RACK-01`, temperatura entre 31.2 y 31.2.

**v1_zero_shot.txt** → válido: sí; valores correctos: sí

```json
{
  "equipo_id": "RACK-01",
  "temperatura_c": 31.2,
  "resumen": "El rack RACK-01 ha alcanzado una temperatura de 31.2 grados.",
  "cola_atencion": "Soporte de infraestructura"
}
```

**v2_few_shot.txt** → válido: sí; valores correctos: sí

```json
{"equipo_id": "RACK-01", "temperatura_c": 31.2, "resumen": "El rack RACK-01 ha alcanzado 31.2 grados, lo que requiere atención inmediata.", "cola_atencion": "Soporte de infraestructura"}
```

## Entrada: Temperatura mal dicha

> El rack uno está como a treinta y algo, creo que 31 y medio

Esperado: equipo `RACK-01`, temperatura entre 31.0 y 32.0.

**v1_zero_shot.txt** → válido: sí; valores correctos: sí

```json
{
  "equipo_id": "RACK-01",
  "temperatura_c": 31.5,
  "resumen": "El rack uno presenta una temperatura de 31.5 grados Celsius.",
  "cola_atencion": "Soporte de infraestructura"
}
```

**v2_few_shot.txt** → válido: sí; valores correctos: sí

```json
{"equipo_id": "RACK-01", "temperatura_c": 31.5, "resumen": "El rack RACK-01 reporta una temperatura de 31.5 grados, lo que requiere atención.", "cola_atencion": "Soporte de infraestructura"}
```

## Entrada: Sin equipo

> Está muy caliente el laboratorio, como a 32 grados

Esperado: equipo `DESCONOCIDO`, temperatura entre 32.0 y 32.0.

**v1_zero_shot.txt** → válido: no; valores correctos: sí (esquema: 1 validation error for TicketPayload)

```json
{
  "equipo_id": "DESCONOCIDO",
  "temperatura_c": 32.0,
  "resumen": "La temperatura en el laboratorio está muy alta, alcanzando los 32 grados.",
  "cola_atencion": "Soporte de infraestructura"
}
```

**v2_few_shot.txt** → válido: no; valores correctos: sí (esquema: 1 validation error for TicketPayload)

```json
{"equipo_id": "DESCONOCIDO", "temperatura_c": 32.0, "resumen": "Se reporta una temperatura de 32 grados en el laboratorio, sin especificar el equipo afectado.", "cola_atencion": "Soporte de infraestructura"}
```

## Entrada: Temperatura con coma

> RACK-01 está en 31,2 grados centígrados

Esperado: equipo `RACK-01`, temperatura entre 31.2 y 31.2.

**v1_zero_shot.txt** → válido: sí; valores correctos: sí

```json
{
  "equipo_id": "RACK-01",
  "temperatura_c": 31.2,
  "resumen": "El equipo RACK-01 presenta una temperatura de 31.2 grados centígrados.",
  "cola_atencion": "Soporte de infraestructura"
}
```

**v2_few_shot.txt** → válido: sí; valores correctos: sí

```json
{"equipo_id": "RACK-01", "temperatura_c": 31.2, "resumen": "El rack RACK-01 reporta 31.2 grados, lo que requiere atención para evitar sobrecalentamiento.", "cola_atencion": "Soporte de infraestructura"}
```

## Entrada: Dato ambiguo

> El rack 1 anda caliente, entre 30 y 31 grados

Esperado: equipo `RACK-01`, temperatura entre 30.0 y 31.0.

**v1_zero_shot.txt** → válido: sí; valores correctos: sí

```json
{
  "equipo_id": "RACK-01",
  "temperatura_c": 30.5,
  "resumen": "El rack 1 presenta una temperatura elevada entre 30 y 31 grados centígrados.",
  "cola_atencion": "Soporte de infraestructura"
}
```

**v2_few_shot.txt** → válido: sí; valores correctos: sí

```json
{"equipo_id": "RACK-01", "temperatura_c": 30.5, "resumen": "El rack RACK-01 presenta temperaturas entre 30 y 31 grados, lo que requiere atención.", "cola_atencion": "Soporte de infraestructura"}
```

## Entrada: Equipo con formato raro

> Se calentó el rack número uno, marca 32

Esperado: equipo `RACK-01`, temperatura entre 32.0 y 32.0.

**v1_zero_shot.txt** → válido: sí; valores correctos: sí

```json
{
  "equipo_id": "RACK-01",
  "temperatura_c": 32.0,
  "resumen": "El rack número uno se calentó y alcanzó una temperatura de 32 grados.",
  "cola_atencion": "Soporte de infraestructura"
}
```

**v2_few_shot.txt** → válido: sí; valores correctos: sí

```json
{"equipo_id": "RACK-01", "temperatura_c": 32.0, "resumen": "El rack RACK-01 reporta una temperatura de 32 grados y necesita atención inmediata.", "cola_atencion": "Soporte de infraestructura"}
```
