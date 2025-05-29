from rest_framework.exceptions import ValidationError

def validate_image_file(value):
    # Validar tipo de archivo
    if not value.name.endswith(('.jpg', '.jpeg', '.png')):
        raise ValidationError("Solo se permiten archivos JPG, JPEG y PNG.")

    # Validar tamaño del archivo
    max_size_kb = 500  # Tamaño máximo en KB
    if value.size > max_size_kb * 1024:
        raise ValidationError(
            f"El archivo supera el tamaño máximo permitido de {max_size_kb} KB."
        )
    return value