"""
Sistema de detección de información de contacto en mensajes
Detecta teléfonos, emails, direcciones y redes sociales
"""
import re
from typing import Dict, List, Tuple


class DetectorContacto:
    """
    Detecta y bloquea información de contacto en mensajes
    """
    
    # Patrones para teléfonos chilenos e internacionales
    PATRONES_TELEFONO = [
        r'\+?56\s?9\s?\d{4}\s?\d{4}',  # +56 9 1234 5678
        r'\+?56\s?\d{8,9}',             # +56912345678
        r'9\s?\d{4}\s?\d{4}',           # 9 1234 5678
        r'9\d{8}',                      # 912345678
        r'\(\+?56\)\s?\d{8,9}',         # (+56)912345678
        r'\d{3}[-\s]?\d{3}[-\s]?\d{3,4}',  # 123-456-789
        r'\b\d{8,10}\b',                # 8-10 dígitos seguidos
    ]
    
    # Patrones para emails
    PATRONES_EMAIL = [
        r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
        r'\b\w+\s*@\s*\w+\s*\.\s*\w+\b',  # email con espacios
        r'\b\w+\s*arroba\s*\w+\s*punto\s*\w+\b',  # "usuario arroba gmail punto com"
    ]
    
    # Palabras clave para contacto
    PALABRAS_CLAVE_TELEFONO = [
        r'\btel[eé]fono\b',
        r'\btel\b',
        r'\bfono\b',
        r'\bcell?\b',
        r'\bcelular\b',
        r'\bm[oó]vil\b',
        r'\bwhatsapp\b',
        r'\bwsp\b',
        r'\bwa\b',
        r'\bllama(r|me|nos)?\b',
        r'\bcontact(o|a|ar|ame|anos)?\b',
    ]
    
    PALABRAS_CLAVE_EMAIL = [
        r'\bmail\b',
        r'\bemail\b',
        r'\be-mail\b',
        r'\bcorreo\b',
        r'\barroba\b',
        r'\b@\b',
        r'\bescr[ií]beme\b',
        r'\benv[ií](a|o|ame|ar)\b',
    ]
    
    PALABRAS_CLAVE_DIRECCION = [
        r'\bdireccion\b',
        r'\bdomicilio\b',
        r'\bcasa\b',
        r'\bdirecci[oó]n\b',
        r'\bvivo\s+en\b',
        r'\bestoy\s+en\b',
        r'\bcalle\b',
        r'\bavenida\b',
        r'\bavda\b',
        r'\bav\.\b',
        r'\bdpto\b',
        r'\bdepartamento\b',
        r'\bcomuna\b',
        r'\bbarrio\b',
        r'\bpuedes?\s+venir\b',
        r'\bven\s+a\b',
        r'\bvamos\s+a\b',
    ]
    
    PALABRAS_CLAVE_REDES = [
        r'\binstagram\b',
        r'\bfacebook\b',
        r'\btwitter\b',
        r'\btiktok\b',
        r'\btelegram\b',
        r'\bsigeme\b',
        r'\bs[ií]gueme\b',
        r'\bagregate\b',
        r'\bag[ér]egame\b',
    ]
    
    @classmethod
    def detectar_telefono(cls, texto: str) -> List[str]:
        """Detecta números de teléfono en el texto"""
        telefonos = []
        for patron in cls.PATRONES_TELEFONO:
            matches = re.findall(patron, texto, re.IGNORECASE)
            telefonos.extend(matches)
        return list(set(telefonos))  # Eliminar duplicados
    
    @classmethod
    def detectar_email(cls, texto: str) -> List[str]:
        """Detecta direcciones de email en el texto"""
        emails = []
        for patron in cls.PATRONES_EMAIL:
            matches = re.findall(patron, texto, re.IGNORECASE)
            emails.extend(matches)
        return list(set(emails))
    
    @classmethod
    def detectar_palabras_clave(cls, texto: str, patrones: List[str]) -> List[str]:
        """Detecta palabras clave en el texto"""
        palabras_encontradas = []
        for patron in patrones:
            if re.search(patron, texto, re.IGNORECASE):
                palabras_encontradas.append(patron.replace('\\b', '').replace('?', ''))
        return palabras_encontradas
    
    @classmethod
    def analizar_mensaje(cls, texto: str) -> Dict:
        """
        Analiza un mensaje completo y retorna información sobre contactos detectados
        """
        resultado = {
            'contiene_contacto': False,
            'telefonos': [],
            'emails': [],
            'palabras_telefono': [],
            'palabras_email': [],
            'palabras_direccion': [],
            'palabras_redes': [],
            'tipo_infraccion': [],
            'gravedad': 'leve',
        }
        
        # Detectar teléfonos
        telefonos = cls.detectar_telefono(texto)
        if telefonos:
            resultado['contiene_contacto'] = True
            resultado['telefonos'] = telefonos
            resultado['tipo_infraccion'].append('telefono')
        
        # Detectar emails
        emails = cls.detectar_email(texto)
        if emails:
            resultado['contiene_contacto'] = True
            resultado['emails'] = emails
            resultado['tipo_infraccion'].append('email')
        
        # Detectar palabras clave
        palabras_tel = cls.detectar_palabras_clave(texto, cls.PALABRAS_CLAVE_TELEFONO)
        if palabras_tel:
            resultado['palabras_telefono'] = palabras_tel
            if not telefonos:  # Si menciona teléfono pero no lo escribe
                resultado['contiene_contacto'] = True
                resultado['tipo_infraccion'].append('telefono')
        
        palabras_mail = cls.detectar_palabras_clave(texto, cls.PALABRAS_CLAVE_EMAIL)
        if palabras_mail:
            resultado['palabras_email'] = palabras_mail
            if not emails:
                resultado['contiene_contacto'] = True
                resultado['tipo_infraccion'].append('email')
        
        palabras_dir = cls.detectar_palabras_clave(texto, cls.PALABRAS_CLAVE_DIRECCION)
        if palabras_dir:
            resultado['palabras_direccion'] = palabras_dir
            resultado['contiene_contacto'] = True
            resultado['tipo_infraccion'].append('direccion')
        
        palabras_redes = cls.detectar_palabras_clave(texto, cls.PALABRAS_CLAVE_REDES)
        if palabras_redes:
            resultado['palabras_redes'] = palabras_redes
            resultado['contiene_contacto'] = True
            resultado['tipo_infraccion'].append('redes_sociales')
        
        # Determinar gravedad
        num_infracciones = len(resultado['tipo_infraccion'])
        if num_infracciones >= 3:
            resultado['gravedad'] = 'grave'
        elif num_infracciones >= 2:
            resultado['gravedad'] = 'moderada'
        else:
            resultado['gravedad'] = 'leve'
        
        # Determinar tipo principal
        if len(resultado['tipo_infraccion']) > 1:
            resultado['tipo_principal'] = 'multiple'
        elif resultado['tipo_infraccion']:
            resultado['tipo_principal'] = resultado['tipo_infraccion'][0]
        else:
            resultado['tipo_principal'] = None
        
        return resultado
    
    @classmethod
    def censurar_mensaje(cls, texto: str, analisis: Dict) -> str:
        """
        Censura la información de contacto en el mensaje
        """
        texto_censurado = texto
        
        # Censurar teléfonos
        for telefono in analisis['telefonos']:
            texto_censurado = texto_censurado.replace(telefono, '[TELÉFONO BLOQUEADO]')
        
        # Censurar emails
        for email in analisis['emails']:
            texto_censurado = texto_censurado.replace(email, '[EMAIL BLOQUEADO]')
        
        return texto_censurado
