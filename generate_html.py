import csv
import re
import os

input_file = 'peluquerias_sin_web_movil.csv'
output_html = 'index.html'

def clean_phone_for_whatsapp(phone_str):
    # Remove all non-digit characters
    digits = re.sub(r'\D', '', phone_str)
    # Ensure it starts with country code (assuming 34 for Spain if missing, though dataset seems to have it)
    if not digits.startswith('34') and len(digits) == 9:
         digits = '34' + digits
    return digits

html_template_start = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Peluquerías - Contacto WhatsApp</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: #f0f2f5;
            margin: 0;
            padding: 20px;
            display: flex;
            flex-direction: column;
            align-items: center;
        }
        h1 {
            color: #333;
            margin-bottom: 30px;
        }
        .container {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 20px;
            width: 100%;
            max_width: 1200px;
        }
        .card {
            background: white;
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            transition: transform 0.2s;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }
        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 12px rgba(0,0,0,0.15);
        }
        .title {
            font-size: 1.1em;
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 15px;
        }
        .phone {
            color: #7f8c8d;
            margin-bottom: 15px;
            font-size: 0.9em;
        }
        .whatsapp-btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            background-color: #25D366;
            color: white;
            text-decoration: none;
            padding: 10px 15px;
            border-radius: 25px;
            font-weight: bold;
            transition: background-color 0.3s;
        }
        .whatsapp-btn:hover {
            background-color: #128C7E;
        }
        .whatsapp-icon {
            margin-right: 8px;
            width: 20px;
            height: 20px;
            fill: white;
        }
        .status-container {
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid #eee;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }
        .status-option {
            display: flex;
            align-items: center;
            cursor: pointer;
            user-select: none;
            font-size: 0.9em;
            color: #555;
        }
        .status-option input {
            margin-right: 10px;
            cursor: pointer;
        }
        .card.contacted {
            background-color: #e8f5e9;
            border: 1px solid #a5d6a7;
        }
        .card.contacted .title {
            color: #2e7d32;
        }
        .card.failed {
            background-color: #ffebee;
            border: 1px solid #ef9a9a;
            opacity: 0.8;
        }
        .card.failed .title {
            color: #c62828;
            text-decoration: line-through;
        }
    </style>
</head>
<body>
    <h1>Listado de Peluquerías (WhatsApp)</h1>
    <div class="container">
"""

html_template_end = """
    </div>
    <script>
        document.addEventListener('DOMContentLoaded', () => {
            const radios = document.querySelectorAll('input[type="radio"]');
            
            radios.forEach(radio => {
                const id = radio.name.replace('status_', '');
                const card = radio.closest('.card');
                
                // Cargar estado guardado
                const savedStatus = localStorage.getItem('status_' + id);
                if (savedStatus === radio.value) {
                    radio.checked = true;
                    card.classList.add(savedStatus);
                }
                
                // Guardar cambios
                radio.addEventListener('change', (e) => {
                    const status = e.target.value;
                    
                    // Actualizar localStorage
                    localStorage.setItem('status_' + id, status);
                    
                    // Actualizar clases visuales
                    card.classList.remove('contacted', 'failed');
                    card.classList.add(status);
                });
            });
            
            // Migración de datos antiguos (checkboxes) a nuevo formato si es necesario
            // Se puede eliminar en el futuro
            const oldKeys = Object.keys(localStorage).filter(k => k.startsWith('contacted_'));
            oldKeys.forEach(key => {
                if (localStorage.getItem(key) === 'true') {
                    const id = key.replace('contacted_', '');
                    localStorage.setItem('status_' + id, 'contacted');
                    localStorage.removeItem(key);
                    
                    // Actualizar UI si el elemento existe
                    const radio = document.querySelector(`input[name="status_${id}"][value="contacted"]`);
                    if (radio) {
                        radio.checked = true;
                        radio.closest('.card').classList.add('contacted');
                    }
                }
            });
        });
    </script>
</body>
</html>
"""

card_template = """
        <div class="card">
            <div class="title">{title}</div>
            <div class="phone">📞 {display_phone}</div>
            <a href="https://wa.me/{clean_phone}" target="_blank" class="whatsapp-btn">
                <svg class="whatsapp-icon" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 448 512"><!--!Font Awesome Free 6.5.1 by @fontawesome - https://fontawesome.com License - https://fontawesome.com/license/free Copyright 2024 Fonticons, Inc.--><path d="M380.9 97.1C339 55.1 283.2 32 223.9 32c-122.4 0-222 99.6-222 222 0 39.1 10.2 77.3 29.6 111L0 480l117.7-30.9c32.4 17.7 68.9 27 106.1 27h.1c122.3 0 224.1-99.6 224.1-222 0-59.3-25.2-115-67.1-157zm-157 341.6c-33.2 0-65.7-8.9-94-25.7l-6.7-4-69.8 18.3L72 359.2l-4.4-7c-18.5-29.4-28.2-63.3-28.2-98.2 0-101.7 82.8-184.5 184.6-184.5 49.3 0 95.6 19.2 130.4 54.1 34.8 34.9 56.2 81.2 56.1 130.5 0 101.8-84.9 184.6-186.6 184.6zm101.2-138.2c-5.5-2.8-32.8-16.2-37.9-18-5.1-1.9-8.8-2.8-12.5 2.8-3.7 5.6-14.3 18-17.6 21.8-3.2 3.7-6.5 4.2-12 1.4-32.6-16.3-54-29.1-75.5-66-5.7-9.8 5.7-9.1 16.3-30.3 1.8-3.7 .9-6.9-.5-9.7-1.4-2.8-12.5-30.1-17.1-41.2-4.5-10.8-9.1-9.3-12.5-9.5-3.2-.2-6.9-.2-10.6-.2-3.7 0-9.7 1.4-14.8 6.9-5.1 5.6-19.4 19-19.4 46.3 0 27.3 19.9 53.7 22.6 57.4 2.8 3.7 39.1 59.7 94.8 83.8 35.2 15.2 49 16.5 66.6 13.9 10.7-1.6 32.8-13.4 37.4-26.4 4.6-13 4.6-24.1 3.2-26.4-1.3-2.5-5-4-10.5-6.7z"/></svg>
                Contactar por WhatsApp
            </a>
            <div class="status-container">
                <label class="status-option">
                    <input type="radio" name="status_{clean_phone}" value="contacted">
                    <span>✅ Ya contactado</span>
                </label>
                <label class="status-option">
                    <input type="radio" name="status_{clean_phone}" value="failed">
                    <span>❌ No existe / Error</span>
                </label>
            </div>
        </div>
"""

cards_html = ""

if not os.path.exists(input_file):
    print(f"Error: Input file '{input_file}' not found.")
    exit(1)

with open(input_file, mode='r', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        title = row.get('title', 'Sin nombre')
        phone = row.get('phone', '')
        
        if phone:
            clean_phone = clean_phone_for_whatsapp(phone)
            cards_html += card_template.format(
                title=title,
                display_phone=phone,
                clean_phone=clean_phone
            )

full_html = html_template_start + cards_html + html_template_end

with open(output_html, 'w', encoding='utf-8') as f:
    f.write(full_html)

print(f"HTML generado exitosamente en: {output_html}")
