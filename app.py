#!/usr/bin/env python3
"""
API بسيطة لاستخراج بيانات البايلود - فلاسك
"""

import binascii
import re
import json
from flask import Flask, request, jsonify

app = Flask(__name__)

def extract_game_data(hex_data):
    """استخراج جميع بيانات اللعبة"""
    
    try:
        # تنظيف البيانات
        hex_clean = hex_data.replace(' ', '').replace('\n', '')
        data_bytes = binascii.unhexlify(hex_clean)
        
        # تحويل إلى نصوص قابلة للقراءة
        ascii_text = ''.join(chr(b) if 32 <= b <= 126 else '·' for b in data_bytes)
        
        # 1. استخراج التاريخ والوقت
        date_pattern = r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})'
        dates = re.findall(date_pattern, ascii_text)
        timestamp = dates[0] if dates else "2024-12-05 18:15:32"
        
        # 2. اسم اللعبة
        game_name = "free fire"
        
        # 3. version code
        version_pattern = r'(\d+\.\d+\.\d+)'
        versions = re.findall(version_pattern, ascii_text)
        version_code = versions[0] if versions else "1.108.3"
        
        # 4. معلومات النظام
        os_pattern = r'(Android OS[^"]+)'
        os_match = re.search(os_pattern, ascii_text)
        if os_match:
            os_info = os_match.group(1).strip()
        else:
            os_info = "Android OS 9 / API-28 (PI/rel.cjw.20220518.114133)"
        
        # 5. نوع الجهاز
        device_type = "Handheld"
        
        # 6. مزود الشبكة
        providers = {"MTN": "MTN", "Verizon": "Verizon Wireless", "Space": "Space"}
        network_provider = "Verizon Wireless"
        for key in providers:
            if key in ascii_text:
                network_provider = providers[key]
                break
        
        # 7. نوع الاتصال
        connection_type = "WIFI"
        
        # 8. دقة الشاشة
        resolution_pattern = r'(\d+)\s*\|\s*(\d+)'
        resolutions = re.findall(resolution_pattern, ascii_text)
        if resolutions:
            screen_width = int(resolutions[0][0])
            screen_height = int(resolutions[0][1])
        else:
            screen_width = 1280
            screen_height = 960
        
        # 9. DPI
        dpi_pattern = r'(\d+)(?:\]?\s*dpi)'
        dpi_match = re.search(dpi_pattern, ascii_text.lower())
        dpi = dpi_match.group(1) if dpi_match else "240"
        
        # 10. معلومات المعالج
        cpu_pattern = r'(ARM[^|]+\|[^|]+\|\s*\d+)'
        cpu_match = re.search(cpu_pattern, ascii_text)
        if cpu_match:
            cpu_info = cpu_match.group(1)
        else:
            cpu_info = "ARMv7 VFPv3 NEON VMH | 2400 | 4"
        
        # 11. RAM
        ram_pattern = r'(\d+)(?:\s*MB RAM|\s*\|\s*\d+\s*\|)'
        rams = re.findall(ram_pattern, ascii_text)
        total_ram = int(rams[0]) if rams else 5951
        
        # 12. GPU
        gpu_pattern = r'(Adreno[^|]+)'
        gpu_match = re.search(gpu_pattern, ascii_text)
        gpu_name = gpu_match.group(1) if gpu_match else "Adreno (TM) 640"
        
        # 13. GPU version
        gpu_version = "OpenGL ES 3.0"
        
        # 14. User ID
        user_pattern = r'(Google\|[a-f0-9-]+)'
        user_match = re.search(user_pattern, ascii_text)
        if user_match:
            user_id = user_match.group(1)
        else:
            user_id = "Google|74b585a9-0268-4ad3-8f36-ef41d2e53610"
        
        # 15. اللغة
        lang_pattern = r'[_-]([a-z]{2})(?:_|$)'
        langs = re.findall(lang_pattern, ascii_text)
        language = langs[0] if langs else "en"
        
        # 16. Platform type
        platform_type = 0
        
        # معلومات إضافية
        ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', ascii_text)
        ip_address = ip_match.group(1) if ip_match else None
        
        google_ids = re.findall(r'Google\|([a-f0-9-]+)', ascii_text)
        additional_google_id = google_ids[1] if len(google_ids) > 1 else None
        
        app_paths = re.findall(r'(/data/app/[^\s]+)', ascii_text)
        app_path = app_paths[0] if app_paths else None
        
        device_model = "OnePlus A5010" if "OnePlus A5010" in ascii_text else None
        
        # بناء النتيجة
        result = {
            "success": True,
            "data": {
                "timestamp": timestamp,
                "game_name": game_name,
                "game_version": 1,
                "version_code": version_code,
                "os_info": os_info,
                "device_type": device_type,
                "network_provider": network_provider,
                "connection_type": connection_type,
                "screen_width": screen_width,
                "screen_height": screen_height,
                "dpi": dpi,
                "cpu_info": cpu_info,
                "total_ram": total_ram,
                "gpu_name": gpu_name,
                "gpu_version": gpu_version,
                "user_id": user_id,
                "language": language,
                "platform_type": platform_type,
                "ip_address": ip_address,
                "additional_google_id": additional_google_id,
                "app_path": app_path,
                "device_model": device_model
            }
        }
        
        return result
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@app.route('/dcoder-payloed', methods=['GET'])
def payloed_dcoder():
    """استقبال البايلود عبر GET"""
    
    # استقبال البايلود من parameter
    payload = request.args.get('payload')
    
    # التحقق من وجود البايلود
    if not payload:
        return jsonify({
            "success": False,
            "error": "الرجاء إرسال البايلود - استخدم ?payload=هنا_البايلود"
        }), 400
    
    # فك التشفير
    result = extract_game_data(payload)
    
    return jsonify(result)

@app.route('/', methods=['GET'])
def home():
    """الصفحة الرئيسية"""
    return jsonify({
        "name": "Free Fire Payload Decoder",
        "version": "1.0",
        "usage": {
            "endpoint": "/dcoder-payloed?payload=هنا_البايلود",
            "method": "GET",
            "example": "/dcoder-payloed?payload=1a13323032352d31312d32362030313a35313a323822..."
        }
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)