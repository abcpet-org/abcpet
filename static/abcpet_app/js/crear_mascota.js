// ===== CONFIGURACIÓN INICIAL =====
class PetProfileCreator {
    constructor() {
        this.currentSection = 1;
        this.totalSections = 4;
        this.formData = {};
        this.uploadedFiles = [];
        
        this.init();
    }
    
    init() {
        this.bindEvents();
        this.updateProgress();
        this.loadExistingData();
        
        // Inicializar campo de horario de alimentación con valor vacío
        this.updateMultiSelectField('horario_alimentacion', []);
    }
    
    // ===== EVENT LISTENERS =====
    bindEvents() {
        // Navegación
        document.querySelectorAll('[data-next]').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const sectionNum = parseInt(e.target.dataset.next);
                this.nextSection(sectionNum);
            });
        });
        
        document.querySelectorAll('[data-prev]').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const sectionNum = parseInt(e.target.dataset.prev);
                this.prevSection(sectionNum);
            });
        });
        
        // Selecciones
        this.bindPetTypeSelection();
        this.bindOptionSelections();
        this.bindSwitches();
        this.bindFileUpload();
        this.bindFormValidation();
    }
    
    bindPetTypeSelection() {
        document.querySelectorAll('.pet-type-card').forEach(card => {
            card.addEventListener('click', (e) => {
                const type = e.currentTarget.dataset.type;
                this.selectPetType(type);
            });
        });
    }
    
    bindOptionSelections() {
        document.querySelectorAll('.option-button').forEach(button => {
            button.addEventListener('click', (e) => {
                const group = e.currentTarget.dataset.group;
                const value = e.currentTarget.dataset.value;
                this.selectOption(group, value, e.currentTarget);
            });
        });
    }
    
    bindSwitches() {
        document.querySelectorAll('.switch input').forEach(input => {
            input.addEventListener('change', (e) => {
                const field = e.target.name;
                const value = e.target.checked;
                this.formData[field] = value;
                
                // Manejar visibilidad de campos de medicación
                if (field === 'consume_medicacion') {
                    this.toggleMedicationFields(value);
                }
            });
        });
    }
    
    toggleMedicationFields(show) {
        const medicationDetails = document.getElementById('medicationDetails');
        if (medicationDetails) {
            if (show) {
                medicationDetails.classList.remove('hidden');
                medicationDetails.style.display = 'block';
                medicationDetails.classList.add('slide-up');
            } else {
                medicationDetails.classList.add('hidden');
                medicationDetails.style.display = 'none';
                // Limpiar campos
                medicationDetails.querySelectorAll('input, textarea').forEach(field => {
                    field.value = '';
                });
            }
        }
    }
    
    bindFileUpload() {
        const fileInput = document.getElementById('galeria_fotos');
        if (fileInput) {
            fileInput.addEventListener('change', (e) => {
                this.handleFileUpload(e.target.files);
            });
        }
        
        // Drag and drop
        const uploadArea = document.querySelector('.photo-upload-area');
        if (uploadArea) {
            uploadArea.addEventListener('dragover', (e) => {
                e.preventDefault();
                uploadArea.classList.add('drag-over');
            });
            
            uploadArea.addEventListener('dragleave', () => {
                uploadArea.classList.remove('drag-over');
            });
            
            uploadArea.addEventListener('drop', (e) => {
                e.preventDefault();
                uploadArea.classList.remove('drag-over');
                this.handleFileUpload(e.dataTransfer.files);
            });
        }
    }
    
    bindFormValidation() {
        // Validación en tiempo real
        document.querySelectorAll('.form-input').forEach(input => {
            input.addEventListener('blur', () => {
                this.validateField(input);
            });
            
            input.addEventListener('input', () => {
                this.clearError(input);
            });
        });
    }
    
    // ===== SELECCIONES =====
    selectPetType(type) {
        // Limpiar selecciones anteriores
        document.querySelectorAll('.pet-type-card').forEach(card => {
            card.classList.remove('selected');
        });
        
        // Seleccionar el nuevo tipo
        document.querySelector(`[data-type="${type}"]`).classList.add('selected');
        
        // Actualizar input oculto
        const input = document.querySelector('[name="tipo_mascota"]');
        if (input) input.value = type;
        
        // Cargar razas
        this.loadBreeds(type);
        
        // Limpiar error
        this.clearError(document.querySelector('[name="tipo_mascota"]'));
    }
    
    selectOption(group, value, element) {
        // Verificar si es selección múltiple
        const isMultipleSelect = element.classList.contains('multiple-select');
        
        if (isMultipleSelect) {
            // Para selección múltiple (como horario_alimentacion)
            if (element.classList.contains('selected')) {
                // Deseleccionar
                element.classList.remove('selected');
            } else {
                // Seleccionar
                element.classList.add('selected');
            }
            
            // Obtener todos los valores seleccionados
            const selectedElements = document.querySelectorAll(`[data-group="${group}"].selected`);
            const selectedValues = Array.from(selectedElements).map(el => el.dataset.value);
            
            // Para MultiSelectField, necesitamos crear múltiples inputs con el mismo nombre
            this.updateMultiSelectField(group, selectedValues);
            
            // Guardar en formData
            this.formData[group] = selectedValues;
        } else {
            // Para selección única (comportamiento original)
            // Limpiar selecciones del grupo
            document.querySelectorAll(`[data-group="${group}"]`).forEach(btn => {
                btn.classList.remove('selected');
            });
            
            // Seleccionar la nueva opción
            element.classList.add('selected');
            
            // Actualizar input oculto
            const input = document.querySelector(`[name="${group}"]`);
            if (input) input.value = value;
            
            // Guardar en formData
            this.formData[group] = value;
        }
        
        // Limpiar error
        const input = document.querySelector(`[name="${group}"]`);
        this.clearError(input);
    }
    
    updateMultiSelectField(fieldName, values) {
        // Remover todos los inputs existentes para este campo
        const existingInputs = document.querySelectorAll(`input[name="${fieldName}"]`);
        existingInputs.forEach(input => input.remove());
        
        // Crear un input oculto para cada valor seleccionado
        const form = document.getElementById('petProfileForm');
        values.forEach(value => {
            const input = document.createElement('input');
            input.type = 'hidden';
            input.name = fieldName;
            input.value = value;
            form.appendChild(input);
        });
        
        // Si no hay valores seleccionados, crear un input vacío para evitar errores de validación
        if (values.length === 0) {
            const input = document.createElement('input');
            input.type = 'hidden';
            input.name = fieldName;
            input.value = '';
            form.appendChild(input);
        }
    }
    
    // ===== NAVEGACIÓN =====
    nextSection(currentSection) {
        if (this.validateSection(currentSection)) {
            this.showSection(currentSection + 1);
        }
    }
    
    prevSection(currentSection) {
        this.showSection(currentSection - 1);
    }
    
    showSection(sectionNum) {
        if (sectionNum < 1 || sectionNum > this.totalSections) return;
        
        // Ocultar sección actual
        document.querySelectorAll('.form-section').forEach(section => {
            section.classList.add('hidden');
        });
        
        // Mostrar nueva sección
        const newSection = document.querySelector(`[data-section="${sectionNum}"]`);
        if (newSection) {
            newSection.classList.remove('hidden');
            newSection.classList.add('fade-in');
        }
        
        // Actualizar estado
        this.currentSection = sectionNum;
        this.updateProgress();
        
        // Scroll suave al top
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
    
    // ===== PROGRESO =====
    updateProgress() {
        const progressLine = document.querySelector('.progress-line');
        const progressSteps = document.querySelectorAll('.progress-step');
        
        // Actualizar línea de progreso
        const progressPercent = ((this.currentSection - 1) / (this.totalSections - 1)) * 100;
        if (progressLine) {
            progressLine.style.width = `${progressPercent}%`;
        }
        
        // Actualizar pasos
        progressSteps.forEach((step, index) => {
            const stepNum = index + 1;
            const circle = step.querySelector('.step-circle');
            
            step.classList.remove('active', 'completed');
            
            if (stepNum < this.currentSection) {
                step.classList.add('completed');
                circle.innerHTML = '✓';
            } else if (stepNum === this.currentSection) {
                step.classList.add('active');
                circle.innerHTML = stepNum;
            } else {
                circle.innerHTML = stepNum;
            }
        });
    }
    
    // ===== VALIDACIÓN =====
    validateSection(sectionNum) {
        const section = document.querySelector(`[data-section="${sectionNum}"]`);
        if (!section) return false;
        
        let isValid = true;
        const requiredFields = section.querySelectorAll('[required]');
        
        requiredFields.forEach(field => {
            if (!this.validateField(field)) {
                isValid = false;
            }
        });
        
        // Validaciones específicas por sección
        switch(sectionNum) {
            case 1:
                isValid = this.validateSection1() && isValid;
                break;
            case 2:
                isValid = this.validateSection2() && isValid;
                break;
            case 3:
                isValid = this.validateSection3() && isValid;
                break;
        }
        
        return isValid;
    }
    
    validateSection1() {
        let isValid = true;
        
        // Validar tipo de mascota
        if (!this.formData.tipo_mascota && !document.querySelector('[name="tipo_mascota"]')?.value) {
            this.showError(document.querySelector('.pet-type-selector'), 'Por favor selecciona un tipo de mascota');
            isValid = false;
        }
        
        return isValid;
    }
    
    validateSection2() {
        let isValid = true;
        
        // Validar nivel de energía
        if (!this.formData.nivel_energia && !document.querySelector('[name="nivel_energia"]')?.value) {
            this.showError(document.querySelector('[data-group="nivel_energia"]')?.parentElement, 'Por favor selecciona un nivel de energía');
            isValid = false;
        }
        
        // Validar horario de alimentación
        const selectedHorarios = document.querySelectorAll('[data-group="horario_alimentacion"].selected');
        if (selectedHorarios.length === 0) {
            this.showError(document.querySelector('#horarioAlimentacionGroup')?.parentElement, 'Por favor selecciona al menos un horario de alimentación');
            isValid = false;
        }
        
        return isValid;
    }
    
    validateSection3() {
        return true; // Implementar validaciones específicas si es necesario
    }
    
    validateField(field) {
        if (!field) return true;
        
        const value = field.value?.trim();
        let isValid = true;
        
        // Limpiar errores previos
        this.clearError(field);
        
        // Validar campos requeridos
        if (field.hasAttribute('required') && !value) {
            this.showError(field, 'Este campo es obligatorio');
            isValid = false;
        }
        
        // Validaciones específicas por tipo
        if (value) {
            switch(field.type) {
                case 'email':
                    if (!this.isValidEmail(value)) {
                        this.showError(field, 'Por favor ingresa un email válido');
                        isValid = false;
                    }
                    break;
                case 'number':
                    if (isNaN(value) || value <= 0) {
                        this.showError(field, 'Por favor ingresa un número válido');
                        isValid = false;
                    }
                    break;
                case 'date':
                    if (!this.isValidDate(value)) {
                        this.showError(field, 'Por favor ingresa una fecha válida');
                        isValid = false;
                    }
                    break;
            }
        }
        
        return isValid;
    }
    
    // ===== UTILIDADES DE VALIDACIÓN =====
    isValidEmail(email) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailRegex.test(email);
    }
    
    isValidDate(date) {
        const dateObj = new Date(date);
        return dateObj instanceof Date && !isNaN(dateObj);
    }
    
    // ===== MANEJO DE ERRORES =====
    showError(field, message) {
        if (!field) return;
        
        field.classList.add('error');
        
        // Buscar o crear elemento de error
        let errorElement = field.parentElement.querySelector('.error-message');
        if (!errorElement) {
            errorElement = document.createElement('div');
            errorElement.className = 'error-message';
            field.parentElement.appendChild(errorElement);
        }
        
        errorElement.textContent = message;
        errorElement.classList.add('show');
    }
    
    clearError(field) {
        if (!field) return;
        
        field.classList.remove('error');
        const errorElement = field.parentElement.querySelector('.error-message');
        if (errorElement) {
            errorElement.classList.remove('show');
        }
    }
    
    // ===== CARGA DE DATOS =====
    async loadBreeds(petType) {
        try {
            const response = await fetch(`/obtener_razas/?tipo_mascota=${petType}`);
            const data = await response.json();
            
            const breedSelect = document.querySelector('[name="raza"]');
            if (breedSelect && data.razas) {
                breedSelect.innerHTML = '<option value="">Selecciona una raza</option>';
                data.razas.forEach(breed => {
                    const option = document.createElement('option');
                    option.value = breed;
                    option.textContent = breed;
                    breedSelect.appendChild(option);
                });
            }
        } catch (error) {
            console.error('Error cargando razas:', error);
        }
    }
    
    loadExistingData() {
        // Cargar datos existentes del formulario si los hay
        document.querySelectorAll('.form-input').forEach(input => {
            if (input.value) {
                this.formData[input.name] = input.value;
            }
        });
    }
    
    // ===== MANEJO DE ARCHIVOS =====
    handleFileUpload(files) {
        const maxFiles = 6;
        const maxSize = 5 * 1024 * 1024; // 5MB
        
        if (this.uploadedFiles.length + files.length > maxFiles) {
            this.showNotification(`Solo puedes subir un máximo de ${maxFiles} imágenes`, 'warning');
            return;
        }
        
        Array.from(files).forEach(file => {
            // Validar tipo de archivo
            if (!file.type.startsWith('image/')) {
                this.showNotification('Solo se permiten archivos de imagen', 'error');
                return;
            }
            
            // Validar tamaño
            if (file.size > maxSize) {
                this.showNotification('El archivo es demasiado grande (máximo 5MB)', 'error');
                return;
            }
            
            this.addPhotoPreview(file);
        });
        
        this.updatePhotoCounter();
    }
    
    addPhotoPreview(file) {
        const previewGrid = document.querySelector('.photo-preview-grid');
        if (!previewGrid) return;
        
        const preview = document.createElement('div');
        preview.className = 'photo-preview';
        
        const img = document.createElement('img');
        const removeBtn = document.createElement('button');
        removeBtn.className = 'photo-remove';
        removeBtn.innerHTML = '×';
        removeBtn.addEventListener('click', () => this.removePhoto(preview, file));
        
        const reader = new FileReader();
        reader.onload = (e) => {
            img.src = e.target.result;
        };
        reader.readAsDataURL(file);
        
        preview.appendChild(img);
        preview.appendChild(removeBtn);
        previewGrid.appendChild(preview);
        
        this.uploadedFiles.push(file);
    }
    
    removePhoto(previewElement, file) {
        previewElement.remove();
        this.uploadedFiles = this.uploadedFiles.filter(f => f !== file);
        this.updatePhotoCounter();
    }
    
    updatePhotoCounter() {
        const counter = document.querySelector('.upload-counter');
        if (counter) {
            counter.textContent = `${this.uploadedFiles.length}/6 fotos`;
        }
    }
    
    // ===== NOTIFICACIONES =====
    showNotification(message, type = 'info') {
        // Crear o actualizar notificación
        let notification = document.querySelector('.notification');
        if (!notification) {
            notification = document.createElement('div');
            notification.className = 'notification';
            document.body.appendChild(notification);
        }
        
        notification.className = `notification ${type}`;
        notification.textContent = message;
        notification.classList.add('show');
        
        // Auto-ocultar después de 3 segundos
        setTimeout(() => {
            notification.classList.remove('show');
        }, 3000);
    }
    
    // ===== ENVÍO DEL FORMULARIO =====
    async submitForm() {
        const form = document.getElementById('petProfileForm');
        if (!form) return;
        
        // Validar todos los campos
        let isValid = true;
        for (let i = 1; i <= this.totalSections; i++) {
            if (!this.validateSection(i)) {
                isValid = false;
                this.showSection(i); // Ir a la primera sección con errores
                break;
            }
        }
        
        if (!isValid) {
            this.showNotification('Por favor completa todos los campos obligatorios', 'error');
            return;
        }
        
        // Mostrar loading
        const submitBtn = document.querySelector('[type="submit"]');
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner"></span> Creando perfil...';
        }
        
        try {
            // Preparar FormData
            const formData = new FormData(form);
            
            // Agregar archivos subidos
            this.uploadedFiles.forEach((file, index) => {
                formData.append(`galeria_fotos_${index}`, file);
            });
            
            // Enviar formulario
            const response = await fetch(form.action, {
                method: 'POST',
                body: formData,
                headers: {
                    'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
                }
            });
            
            if (response.ok) {
                this.showNotification('¡Perfil creado exitosamente!', 'success');
                // Redirigir después de un momento
                setTimeout(() => {
                    window.location.href = '/dashboard/';
                }, 2000);
            } else {
                throw new Error('Error en el servidor');
            }
            
        } catch (error) {
            console.error('Error enviando formulario:', error);
            this.showNotification('Hubo un error al crear el perfil. Inténtalo de nuevo.', 'error');
        } finally {
            // Restaurar botón
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.innerHTML = 'Crear perfil <i class="fas fa-check"></i>';
            }
        }
    }
}

// ===== INICIALIZACIÓN =====
document.addEventListener('DOMContentLoaded', () => {
    window.petCreator = new PetProfileCreator();
});

// ===== UTILIDADES GLOBALES =====
window.PetCreatorUtils = {
    // Función para formatear fechas
    formatDate(date) {
        return new Intl.DateTimeFormat('es-ES').format(new Date(date));
    },
    
    // Función para capitalizar texto
    capitalize(str) {
        return str.charAt(0).toUpperCase() + str.slice(1).toLowerCase();
    },
    
    // Función para validar edad
    validateAge(birthDate) {
        const today = new Date();
        const birth = new Date(birthDate);
        const age = Math.floor((today - birth) / (365.25 * 24 * 60 * 60 * 1000));
        return age >= 0 && age <= 30; // Mascotas entre 0 y 30 años
    }
};
