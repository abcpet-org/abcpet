// ...existing code...

@login_required
@csrf_exempt
def update_profile_picture(request):
    """
    Vista para actualizar la foto de perfil del usuario
    """
    if request.method == 'POST' and request.FILES.get('profile_picture'):
        try:
            profile_picture = request.FILES['profile_picture']
            user = request.user
            user_profile, created = UserProfile.objects.get_or_create(user=user)

            # Validar tipo de archivo
            if not profile_picture.content_type.startswith('image'):
                return JsonResponse({'success': False, 'message': 'El archivo debe ser una imagen'})

            # Validar tamaño (5MB máximo)
            if profile_picture.size > 5 * 1024 * 1024:
                return JsonResponse({'success': False, 'message': 'El archivo es demasiado grande (máximo 5MB)'})

            # Guardar la imagen
            user_profile.profile_picture = profile_picture
            user_profile.save()

            return JsonResponse({
                'success': True,
                'profile_picture_url': user_profile.profile_picture.url,
                'message': 'Foto de perfil actualizada correctamente'
            })

        except Exception as e:
            print(f"Error en update_profile_picture: {e}")
            return JsonResponse({'success': False, 'message': str(e)})

    return JsonResponse({'success': False, 'message': 'No se recibió ninguna imagen'})

// ...existing code...