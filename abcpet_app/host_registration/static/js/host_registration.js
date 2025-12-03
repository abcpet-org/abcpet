/**
 * Host Registration JavaScript Module
 * ==================================
 * 
 * Maneja toda la funcionalidad interactiva del formulario de registro de hosts
 */

class HostRegistration {
    constructor() {
        this.form = document.getElementById('hostRegistrationForm');
        this.submitBtn = document.getElementById('submitBtn');
        this.isSubmitting = false;
        
        this.init();
    }
    
    init() {
        this.initServiceToggles();
        this.initPhotoUpload();
        this.initPricingSuggestions();
        this.initFormValidation();
        this.initProgressTracking();
        this.initAnimations();
        
        console.log('🐾 Host Registration initialized successfully');
    }
    
    /**
     * Inicializar toggles de servicios
     */
    initServiceToggles() {
        const services = ['hotel', 'paseo', 'casa', 'guarderia'];
        
        services.forEach(service => {
            const checkbox = document.getElementById(`id_servicios_${service}`);
            const pricingSection = document.getElementById(`${service}-pricing`);
            
            if (checkbox && pricingSection) {
                // Estado inicial
                this.togglePricingSection(checkbox, pricingSection);
                
                // Event listener
                checkbox.addEventListener('change', () => {
                    this.togglePricingSection(checkbox, pricingSection);
                    this.updateProgress();
                });
            }
        });
    }
    
    /**
     * Toggle sección de precios
     */
    togglePricingSection(checkbox, pricingSection) {
        if (checkbox.checked) {
            pricingSection.style.display = 'block';
            pricingSection.classList.add('animate__animated', 'animate__slideInDown');
            
            // Hacer campos requeridos
            const inputs = pricingSection.querySelectorAll('input[type="number"]');
            inputs.forEach(input => {
                input.required = true;
                input.classList.add('required-field');
            });
        } else {
            pricingSection.style.display = 'none';
            pricingSection.classList.remove('animate__animated', 'animate__slideInDown');
            
            // Quitar requirement
            const inputs = pricingSection.querySelectorAll('input[type="number"]');
            inputs.forEach(input => {
                input.required = false;
                input.classList.remove('required-field');
                input.value = '';
            });
        }
        
        this.animateServiceCard(checkbox.closest('.service-card'));
    }
    
    /**
     * Animar service card
     */
    animateServiceCard(card) {
        card.style.transform = 'scale(1.02)';
        setTimeout(() => {
            card.style.transform = 'scale(1)';
        }, 200);
    }
    
    /**
     * Inicializar subida de fotos con preview
     */
    initPhotoUpload() {
        const photoFields = [
            { input: 'id_foto_perfil_host', preview: 'preview-perfil' },
            { input: 'id_foto_casa_1', preview: 'preview-casa1' },
            { input: 'id_foto_casa_2', preview: 'preview-casa2' }
        ];
        
        photoFields.forEach(field => {
            const input = document.getElementById(field.input);
            const preview = document.getElementById(field.preview);
            
            if (input && preview) {
                input.addEventListener('change', (e) => {
                    this.handlePhotoUpload(e, preview);
                });
                
                // Drag and drop
                preview.parentElement.addEventListener('dragover', (e) => {
                    e.preventDefault();
                    preview.parentElement.classList.add('drag-over');
                });
                
                preview.parentElement.addEventListener('dragleave', () => {
                    preview.parentElement.classList.remove('drag-over');
                });
                
                preview.parentElement.addEventListener('drop', (e) => {
                    e.preventDefault();
                    preview.parentElement.classList.remove('drag-over');
                    
                    const files = e.dataTransfer.files;
                    if (files.length > 0) {
                        input.files = files;
                        this.handlePhotoUpload({ target: input }, preview);
                    }
                });
            }
        });
    }
    
    /**
     * Manejar subida de foto
     */
    handlePhotoUpload(event, preview) {
        const file = event.target.files[0];
        
        if (file) {
            // Validar archivo
            if (!this.validateImageFile(file)) {
                return;
            }
            
            const reader = new FileReader();
            
            reader.onload = (e) => {
                // Crear elemento de imagen
                const img = document.createElement('img');
                img.src = e.target.result;
                img.style.width = '100%';
                img.style.height = '100%';
                img.style.objectFit = 'cover';
                img.style.borderRadius = '8px';
                
                // Reemplazar contenido del preview
                preview.innerHTML = '';
                preview.appendChild(img);
                preview.classList.add('has-image');
                
                // Animar
                preview.style.transform = 'scale(0.9)';
                setTimeout(() => {
                    preview.style.transform = 'scale(1)';
                }, 100);
                
                this.updateProgress();
            };
            
            reader.readAsDataURL(file);
        }
    }
    
    /**
     * Validar archivo de imagen
     */
    validateImageFile(file) {
        const maxSize = 5 * 1024 * 1024; // 5MB
        const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];
        
        if (file.size > maxSize) {
            this.showAlert('error', 'La imagen no puede ser mayor a 5MB');
            return false;
        }
        
        if (!allowedTypes.includes(file.type)) {
            this.showAlert('error', 'Solo se permiten imágenes JPG, PNG o WebP');
            return false;
        }
        
        return true;
    }
    
    /**
     * Inicializar sugerencias de precios
     */
    initPricingSuggestions() {
        const comunaSelect = document.getElementById('id_comuna_host');
        
        if (comunaSelect) {
            comunaSelect.addEventListener('change', () => {
                this.loadPricingSuggestions(comunaSelect.value);
            });
            
            // Cargar sugerencias iniciales
            if (comunaSelect.value) {
                this.loadPricingSuggestions(comunaSelect.value);
            }
        }
        
        // Event listeners para campos de precio
        const priceFields = document.querySelectorAll('.pricing-input');
        priceFields.forEach(field => {
            field.addEventListener('input', (e) => {
                this.formatPriceInput(e.target);
            });
            
            field.addEventListener('blur', (e) => {
                this.validatePriceField(e.target);
            });
        });
    }
    
    /**
     * Cargar sugerencias de precios por comuna
     */
    async loadPricingSuggestions(comuna) {
        if (!comuna) return;
        
        try {
            const response = await fetch(`/host/pricing-suggestions/?comuna=${comuna}`);
            
            if (response.ok) {
                const data = await response.json();
                this.updatePricingSuggestions(data.suggestions);
            }
        } catch (error) {
            console.error('Error loading pricing suggestions:', error);
        }
    }
    
    /**
     * Actualizar sugerencias de precios en la UI
     */
    updatePricingSuggestions(suggestions) {
        const suggestionElements = {
            'hotel_tarifa_noche': suggestions.hotel_dia,
            'paseo_tarifa_manana': suggestions.paseo,
            'casa_tarifa_noche_completa': suggestions.cuidado_casa_dia,
            'guarderia_dia_completo': suggestions.guarderia_dia
        };
        
        Object.entries(suggestionElements).forEach(([fieldName, suggestedPrice]) => {
            const field = document.getElementById(`id_${fieldName}`);
            const suggestionText = document.querySelector(`#${fieldName.replace('_', '-')}-pricing .pricing-suggestion`);
            
            if (field && !field.value) {
                field.placeholder = `$${this.formatPrice(suggestedPrice)}`;
            }
            
            if (suggestionText) {
                suggestionText.textContent = `Sugerido: $${this.formatPrice(suggestedPrice)}`;
            }
        });
    }
    
    /**
     * Formatear input de precio
     */
    formatPriceInput(input) {
        let value = input.value.replace(/\D/g, '');
        
        if (value) {
            // Agregar separadores de miles
            value = parseInt(value).toLocaleString('es-CL');
            input.value = value;
        }
    }
    
    /**
     * Validar campo de precio
     */
    validatePriceField(input) {
        const value = parseInt(input.value.replace(/\D/g, ''));
        const min = parseInt(input.getAttribute('min') || 0);
        const max = parseInt(input.getAttribute('max') || 1000000);
        
        if (value < min || value > max) {
            input.classList.add('is-invalid');
            this.showFieldError(input, `El precio debe estar entre $${this.formatPrice(min)} y $${this.formatPrice(max)}`);
        } else {
            input.classList.remove('is-invalid');
            this.hideFieldError(input);
        }
    }
    
    /**
     * Inicializar validación de formulario
     */
    initFormValidation() {
        // Validación en tiempo real
        const requiredFields = this.form.querySelectorAll('input[required], textarea[required], select[required]');
        
        requiredFields.forEach(field => {
            field.addEventListener('blur', () => {
                this.validateField(field);
            });
            
            field.addEventListener('input', () => {
                if (field.classList.contains('is-invalid')) {
                    this.validateField(field);
                }
                this.updateProgress();
            });
        });
        
        // Validación al enviar
        this.form.addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleFormSubmit();
        });
    }
    
    /**
     * Validar campo individual
     */
    validateField(field) {
        let isValid = true;
        let errorMessage = '';
        
        // Validación básica de requerido
        if (field.required && !field.value.trim()) {
            isValid = false;
            errorMessage = 'Este campo es requerido';
        }
        
        // Validaciones específicas por tipo
        if (isValid && field.value.trim()) {
            switch (field.type) {
                case 'email':
                    if (!this.isValidEmail(field.value)) {
                        isValid = false;
                        errorMessage = 'Formato de email inválido';
                    }
                    break;
                    
                case 'tel':
                    if (!this.isValidPhone(field.value)) {
                        isValid = false;
                        errorMessage = 'Formato de teléfono inválido';
                    }
                    break;
                    
                case 'number':
                    const min = parseInt(field.getAttribute('min') || 0);
                    const max = parseInt(field.getAttribute('max') || Infinity);
                    const value = parseInt(field.value.replace(/\D/g, ''));
                    
                    if (value < min || value > max) {
                        isValid = false;
                        errorMessage = `Valor debe estar entre ${min} y ${max}`;
                    }
                    break;
            }
        }
        
        // Validación específica para descripción
        if (field.id === 'id_descripcion_host' && field.value.trim()) {
            if (field.value.trim().length < 20) {
                isValid = false;
                errorMessage = 'La descripción debe tener al menos 20 caracteres';
            }
        }
        
        // Aplicar resultado de validación
        if (isValid) {
            field.classList.remove('is-invalid');
            field.classList.add('is-valid');
            this.hideFieldError(field);
        } else {
            field.classList.remove('is-valid');
            field.classList.add('is-invalid');
            this.showFieldError(field, errorMessage);
        }
        
        return isValid;
    }
    
    /**
     * Mostrar error de campo
     */
    showFieldError(field, message) {
        const existingError = field.parentElement.querySelector('.field-error');
        if (existingError) {
            existingError.remove();
        }
        
        const errorDiv = document.createElement('div');
        errorDiv.className = 'field-error invalid-feedback d-block';
        errorDiv.textContent = message;
        
        field.parentElement.appendChild(errorDiv);
    }
    
    /**
     * Ocultar error de campo
     */
    hideFieldError(field) {
        const errorDiv = field.parentElement.querySelector('.field-error');
        if (errorDiv) {
            errorDiv.remove();
        }
    }
    
    /**
     * Manejar envío de formulario
     */
    async handleFormSubmit() {
        if (this.isSubmitting) return;
        
        // Validar todos los campos
        const allFields = this.form.querySelectorAll('input, textarea, select');
        let isValid = true;
        
        allFields.forEach(field => {
            if (field.required || field.value.trim()) {
                if (!this.validateField(field)) {
                    isValid = false;
                }
            }
        });
        
        // Validar que al menos un servicio esté seleccionado
        const services = ['servicios_hotel', 'servicios_paseo', 'servicios_casa', 'servicios_guarderia'];
        const selectedServices = services.filter(service => 
            document.getElementById(`id_${service}`)?.checked
        );
        
        if (selectedServices.length === 0) {
            isValid = false;
            this.showAlert('error', 'Debe seleccionar al menos un servicio');
            document.querySelector('.form-section:nth-child(3)').scrollIntoView({ behavior: 'smooth' });
        }
        
        if (!isValid) {
            this.showAlert('error', 'Por favor corrige los errores en el formulario');
            return;
        }
        
        // Proceder con el envío
        this.isSubmitting = true;
        this.setLoadingState(true);
        
        try {
            const formData = new FormData(this.form);
            
            const response = await fetch(this.form.action || window.location.href, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-Requested-With': 'XMLHttpRequest'
                }
            });
            
            if (response.ok) {
                const result = await response.text();
                
                // Si es una redirección, seguirla
                if (response.redirected || result.includes('register_host_success')) {
                    this.showAlert('success', '¡Registro exitoso! Redirigiendo...');
                    setTimeout(() => {
                        window.location.href = response.url || '/host/success/';
                    }, 1500);
                } else {
                    // Mostrar errores si los hay
                    const parser = new DOMParser();
                    const doc = parser.parseFromString(result, 'text/html');
                    const errors = doc.querySelectorAll('.invalid-feedback, .alert-danger');
                    
                    if (errors.length > 0) {
                        this.showAlert('error', 'Por favor corrige los errores en el formulario');
                        // Reemplazar el formulario con la respuesta que contiene errores
                        const newForm = doc.getElementById('hostRegistrationForm');
                        if (newForm) {
                            this.form.innerHTML = newForm.innerHTML;
                            this.init(); // Reinicializar
                        }
                    }
                }
            } else {
                throw new Error('Error en el servidor');
            }
        } catch (error) {
            console.error('Error submitting form:', error);
            this.showAlert('error', 'Error al enviar el formulario. Intenta nuevamente.');
        } finally {
            this.isSubmitting = false;
            this.setLoadingState(false);
        }
    }
    
    /**
     * Establecer estado de carga
     */
    setLoadingState(loading) {
        if (loading) {
            this.submitBtn.classList.add('loading');
            this.submitBtn.disabled = true;
        } else {
            this.submitBtn.classList.remove('loading');
            this.submitBtn.disabled = false;
        }
    }
    
    /**
     * Inicializar seguimiento de progreso
     */
    initProgressTracking() {
        this.updateProgress();
        
        // Actualizar progreso cuando cambien los campos
        const trackingFields = this.form.querySelectorAll('input, textarea, select');
        trackingFields.forEach(field => {
            field.addEventListener('change', () => {
                setTimeout(() => this.updateProgress(), 100);
            });
        });
    }
    
    /**
     * Actualizar progreso
     */
    updateProgress() {
        const totalSections = 5; // Información básica, servicios, fotos, descripción, verificación
        let completedSections = 0;
        
        // Sección 1: Información básica
        const basicFields = ['nombre_host', 'email_host', 'telefono_host', 'direccion'];
        if (basicFields.every(field => {
            const element = document.getElementById(`id_${field}`);
            return element && element.value.trim();
        })) {
            completedSections++;
        }
        
        // Sección 2: Al menos un servicio seleccionado
        const services = ['servicios_hotel', 'servicios_paseo', 'servicios_casa', 'servicios_guarderia'];
        const hasService = services.some(service => {
            const checkbox = document.getElementById(`id_${service}`);
            return checkbox && checkbox.checked;
        });
        if (hasService) completedSections++;
        
        // Sección 3: Al menos una foto
        const photoFields = ['foto_perfil_host', 'foto_casa_1', 'foto_casa_2'];
        const hasPhoto = photoFields.some(field => {
            const element = document.getElementById(`id_${field}`);
            return element && element.files.length > 0;
        });
        if (hasPhoto) completedSections++;
        
        // Sección 4: Descripción
        const descripcion = document.getElementById('id_descripcion_host');
        if (descripcion && descripcion.value.trim().length >= 20) {
            completedSections++;
        }
        
        // Sección 5: Verificación (opcional, cuenta como completada)
        completedSections++;
        
        const progress = Math.round((completedSections / totalSections) * 100);
        this.updateProgressRing(progress);
    }
    
    /**
     * Actualizar ring de progreso
     */
    updateProgressRing(progress) {
        const progressRing = document.querySelector('.progress-ring-circle');
        const progressText = document.querySelector('.progress-text');
        
        if (progressRing && progressText) {
            const radius = 30;
            const circumference = 2 * Math.PI * radius;
            const offset = circumference - (progress / 100) * circumference;
            
            progressRing.style.strokeDasharray = `${circumference} ${circumference}`;
            progressRing.style.strokeDashoffset = offset;
            progressText.textContent = `${progress}%`;
        }
    }
    
    /**
     * Inicializar animaciones
     */
    initAnimations() {
        // Observer para animaciones al hacer scroll
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('animate-in');
                }
            });
        }, { threshold: 0.1 });
        
        // Observar secciones del formulario
        const sections = document.querySelectorAll('.form-section');
        sections.forEach(section => {
            observer.observe(section);
        });
    }
    
    /**
     * Mostrar alerta
     */
    showAlert(type, message) {
        // Remover alertas existentes
        const existingAlerts = document.querySelectorAll('.dynamic-alert');
        existingAlerts.forEach(alert => alert.remove());
        
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show modern-alert dynamic-alert`;
        alertDiv.innerHTML = `
            <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-triangle' : 'info-circle'} me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        // Insertar al inicio del formulario
        this.form.insertBefore(alertDiv, this.form.firstChild);
        
        // Auto-remover después de 5 segundos
        setTimeout(() => {
            if (alertDiv.parentElement) {
                alertDiv.remove();
            }
        }, 5000);
        
        // Scroll hacia la alerta
        alertDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
    
    /**
     * Utilidades de validación
     */
    isValidEmail(email) {
        const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return regex.test(email);
    }
    
    isValidPhone(phone) {
        const cleanPhone = phone.replace(/\D/g, '');
        return cleanPhone.length >= 8 && cleanPhone.length <= 12;
    }
    
    formatPrice(price) {
        return parseInt(price).toLocaleString('es-CL');
    }
}

// Inicializar cuando el DOM esté listo
document.addEventListener('DOMContentLoaded', () => {
    new HostRegistration();
});

// Agregar estilos para drag and drop
const dragDropStyles = `
    .photo-upload-card.drag-over {
        border-color: var(--primary-color);
        background: rgba(0, 123, 255, 0.1);
        transform: scale(1.02);
    }
    
    .animate-in {
        animation: slideInUp 0.6s ease forwards;
    }
    
    @keyframes slideInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
`;

const styleSheet = document.createElement('style');
styleSheet.textContent = dragDropStyles;
document.head.appendChild(styleSheet);
