# Poblamiento inicial (loaddata)
## Ejemplo para areas:

1. Debe ubicar el archivo de datos con esta estructura:
```plaintext
area/
├── fixtures/
│   └── areas.json
├── models.py
├── views.py
└── ...
```

---

2. Formato a considerar:
```plaintext
[
  {
    "model": "area.area",
    "pk": 1,
    "fields": {
      "nombre": "Recursos Humanos"
    }
  },
  {
    "model": "area.area",
    "pk": 2,
    "fields": {
      "nombre": "Finanzas"
    }
  }
]
```
donde:
- "model" → siempre es "app_name.ModelName" en minúsculas.
(si tu app es area y tu modelo Area, entonces "area.area").

- "pk" → opcional, pero útil si quieres IDs fijos.

- "fields" → los campos de tu modelo (nombre, etc.).

---

3. Ejecutar comando de poblamiento

```shell
python manage.py loaddata areas.json
```