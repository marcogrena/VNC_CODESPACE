#!/usr/bin/env python3
"""
Samba Web Admin - Flask version
"""

from flask import Flask, render_template_string, jsonify, request, send_file
from flask_cors import CORS
import subprocess
import os
from datetime import datetime
import shutil

app = Flask(__name__)
CORS(app)

SHARED_DIR = '/home/shared'

def get_service_status():
    status = {}
    for service in ['smbd', 'nmbd']:
        try:
            result = subprocess.run(['service', service, 'status'], 
                                  capture_output=True, text=True, timeout=5)
            status[service] = 'running' if 'running' in result.stdout else 'stopped'
        except:
            status[service] = 'unknown'
    return status

def get_shares():
    try:
        result = subprocess.run(['testparm', '-s', '--section-name'], 
                              capture_output=True, text=True, timeout=5)
        shares = [s.strip() for s in result.stdout.split('\n') if s.strip() and 
                 s not in ['global', 'printers', 'print$']]
        return shares
    except:
        return []

def get_users():
    try:
        result = subprocess.run(['pdbedit', '-L'], 
                              capture_output=True, text=True, timeout=5)
        users = []
        for line in result.stdout.split('\n'):
            if ':' in line:
                users.append(line.split(':')[0])
        return users
    except:
        return []

def get_files(subpath=''):
    files = []
    current_dir = os.path.join(SHARED_DIR, subpath)
    try:
        if os.path.exists(current_dir):
            for item in os.listdir(current_dir):
                path = os.path.join(current_dir, item)
                stat = os.stat(path)
                files.append({
                    'name': item,
                    'size': stat.st_size,
                    'modified': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
                    'is_dir': os.path.isdir(path)
                })
            # Ordina: cartelle prima, poi file, alfabeticamente
            files.sort(key=lambda x: (not x['is_dir'], x['name'].lower()))
    except Exception as e:
        print(f"Error: {e}")
    return files

def get_breadcrumbs(subpath):
    if not subpath:
        return []
    parts = subpath.split('/')
    breadcrumbs = []
    current = ''
    for part in parts:
        if part:
            current = os.path.join(current, part) if current else part
            breadcrumbs.append({'name': part, 'path': current})
    return breadcrumbs

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Samba Web Admin</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif;
            background: #f5f5f5;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            padding: 30px;
        }
        h1 { color: #333; margin-bottom: 10px; }
        h2 { color: #555; margin: 30px 0 15px; padding-bottom: 10px; border-bottom: 2px solid #007bff; }
        .status-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }
        .card {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 6px;
            border-left: 4px solid #007bff;
        }
        .card h3 { color: #333; margin-bottom: 10px; font-size: 16px; }
        .card p { color: #666; font-size: 14px; }
        .status-running { color: #28a745; font-weight: bold; }
        .status-stopped { color: #dc3545; font-weight: bold; }
        .btn {
            background: #007bff;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 14px;
            margin: 5px;
        }
        .btn:hover { background: #0056b3; }
        .btn-success { background: #28a745; }
        .btn-success:hover { background: #218838; }
        .btn-danger { background: #dc3545; }
        .btn-danger:hover { background: #c82333; }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background: #f8f9fa;
            font-weight: 600;
            color: #333;
        }
        tr:hover { background: #f8f9fa; }
        .loading { text-align: center; padding: 20px; color: #666; }
        .breadcrumb {
            background: #f8f9fa;
            padding: 10px 15px;
            border-radius: 5px;
            margin: 15px 0;
        }
        .breadcrumb a {
            color: #007bff;
            text-decoration: none;
            margin: 0 5px;
        }
        .breadcrumb a:hover { text-decoration: underline; }
        .folder-link { color: #007bff; cursor: pointer; text-decoration: none; }
        .folder-link:hover { text-decoration: underline; }
        input[type="text"] {
            padding: 8px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🗂️ Samba Web Admin</h1>
        <p style="color: #666; margin-bottom: 20px;">Interfaccia di gestione per Samba Server</p>
        
        <div class="status-grid">
            <div class="card">
                <h3>Servizio SMB</h3>
                <p id="smbd-status">{{ status.smbd }}</p>
            </div>
            <div class="card">
                <h3>Servizio NetBIOS</h3>
                <p id="nmbd-status">{{ status.nmbd }}</p>
            </div>
            <div class="card">
                <h3>Utenti Samba</h3>
                <p>{{ users|length }} utenti</p>
            </div>
            <div class="card">
                <h3>Condivisioni</h3>
                <p>{{ shares|length }} condivisioni</p>
            </div>
        </div>

        <button class="btn btn-success" onclick="restartServices()">🔄 Riavvia Servizi</button>
        <button class="btn" onclick="location.reload()">🔃 Aggiorna</button>

        <h2>📂 File Condivisi (/home/shared)</h2>
        
        <div class="breadcrumb">
            <a href="/">🏠 Home</a>
            {% for crumb in breadcrumbs %}
                / <a href="/?path={{ crumb.path }}">{{ crumb.name }}</a>
            {% endfor %}
        </div>
        
        <div style="margin: 15px 0;">
            <form id="uploadForm" enctype="multipart/form-data">
                <input type="file" id="fileInput" name="file" style="display: none;">
                <button type="button" class="btn btn-success" onclick="document.getElementById('fileInput').click()">📤 Carica File</button>
                <button type="button" class="btn" onclick="createFolder()">📁 Nuova Cartella</button>
            </form>
        </div>
        
        {% if files %}
        <table>
            <thead>
                <tr>
                    <th>Nome File</th>
                    <th>Dimensione</th>
                    <th>Modificato</th>
                    <th>Azioni</th>
                </tr>
            </thead>
            <tbody>
                {% for file in files %}
                <tr>
                    <td>
                        {% if file.is_dir %}
                        <a href="/?path={{ current_path }}/{{ file.name }}" class="folder-link">📁 {{ file.name }}</a>
                        {% else %}
                        📄 {{ file.name }}
                        {% endif %}
                    </td>
                    <td>{{ file.size|format_bytes }}</td>
                    <td>{{ file.modified }}</td>
                    <td>
                        {% if not file.is_dir %}
                        <button class="btn" style="padding: 5px 10px;" onclick="downloadFile('{{ file.name }}')">⬇️</button>
                        {% endif %}
                        <button class="btn" style="padding: 5px 10px;" onclick="renameFile('{{ file.name }}')">✏️</button>
                        <button class="btn btn-danger" style="padding: 5px 10px;" onclick="deleteFile('{{ file.name }}')">🗑️</button>
                    </td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% else %}
        <p style="color: #666;">Nessun file nella cartella condivisa</p>
        {% endif %}

        <h2>📁 Condivisioni Attive</h2>
        {% if shares %}
        <table>
            <thead><tr><th>Nome Condivisione</th></tr></thead>
            <tbody>
                {% for share in shares %}
                <tr><td>{{ share }}</td></tr>
                {% endfor %}
            </tbody>
        </table>
        {% else %}
        <p style="color: #666;">Nessuna condivisione</p>
        {% endif %}

        <h2>👥 Utenti Samba</h2>
        {% if users %}
        <table>
            <thead><tr><th>Username</th></tr></thead>
            <tbody>
                {% for user in users %}
                <tr><td>{{ user }}</td></tr>
                {% endfor %}
            </tbody>
        </table>
        {% else %}
        <p style="color: #666;">Nessun utente</p>
        {% endif %}
    </div>

    <script>
        const currentPath = '{{ current_path }}';
        
        document.getElementById('fileInput').onchange = async function() {
            const formData = new FormData();
            formData.append('file', this.files[0]);
            formData.append('path', currentPath);
            
            try {
                const response = await fetch('/api/upload', {
                    method: 'POST',
                    body: formData
                });
                const result = await response.json();
                alert(result.message);
                location.reload();
            } catch (error) {
                alert('Errore nel caricamento');
            }
        };

        async function downloadFile(filename) {
            const path = currentPath ? `${currentPath}/${filename}` : filename;
            window.location.href = `/api/download/${encodeURIComponent(path)}`;
        }

        async function deleteFile(filename) {
            if (confirm(`Eliminare "${filename}"?`)) {
                try {
                    const path = currentPath ? `${currentPath}/${filename}` : filename;
                    const response = await fetch('/api/delete', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ filename: path })
                    });
                    const result = await response.json();
                    alert(result.message);
                    location.reload();
                } catch (error) {
                    alert('Errore nell\\'eliminazione');
                }
            }
        }

        async function renameFile(oldname) {
            const newname = prompt(`Rinomina "${oldname}" in:`, oldname);
            if (newname && newname !== oldname) {
                try {
                    const oldpath = currentPath ? `${currentPath}/${oldname}` : oldname;
                    const newpath = currentPath ? `${currentPath}/${newname}` : newname;
                    const response = await fetch('/api/rename', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ oldname: oldpath, newname: newpath })
                    });
                    const result = await response.json();
                    alert(result.message);
                    location.reload();
                } catch (error) {
                    alert('Errore nella rinominazione');
                }
            }
        }

        async function createFolder() {
            const foldername = prompt('Nome della nuova cartella:');
            if (foldername) {
                try {
                    const path = currentPath ? `${currentPath}/${foldername}` : foldername;
                    const response = await fetch('/api/mkdir', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ foldername: path })
                    });
                    const result = await response.json();
                    alert(result.message);
                    location.reload();
                } catch (error) {
                    alert('Errore nella creazione della cartella');
                }
            }
        }

        async function restartServices() {
            if (confirm('Riavviare i servizi Samba?')) {
                try {
                    const response = await fetch('/api/restart', { method: 'POST' });
                    const result = await response.json();
                    alert(result.message);
                    location.reload();
                } catch (error) {
                    alert('Errore nel riavvio');
                }
            }
        }
    </script>
</body>
</html>
"""

@app.template_filter('format_bytes')
def format_bytes(bytes):
    if bytes == 0:
        return '0 B'
    k = 1024
    sizes = ['B', 'KB', 'MB', 'GB']
    i = 0
    while bytes >= k and i < len(sizes) - 1:
        bytes /= k
        i += 1
    return f'{bytes:.1f} {sizes[i]}'

@app.route('/')
def index():
    current_path = request.args.get('path', '').strip('/')
    return render_template_string(
        HTML_TEMPLATE,
        status=get_service_status(),
        shares=get_shares(),
        users=get_users(),
        files=get_files(current_path),
        current_path=current_path,
        breadcrumbs=get_breadcrumbs(current_path)
    )

@app.route('/api/status')
def api_status():
    return jsonify(get_service_status())

@app.route('/api/shares')
def api_shares():
    return jsonify(get_shares())

@app.route('/api/users')
def api_users():
    return jsonify(get_users())

@app.route('/api/files')
def api_files():
    current_path = request.args.get('path', '').strip('/')
    return jsonify(get_files(current_path))

@app.route('/api/upload', methods=['POST'])
def api_upload():
    try:
        file = request.files['file']
        subpath = request.form.get('path', '').strip('/')
        if file:
            filename = os.path.basename(file.filename)
            target_dir = os.path.join(SHARED_DIR, subpath) if subpath else SHARED_DIR
            filepath = os.path.join(target_dir, filename)
            file.save(filepath)
            os.chmod(filepath, 0o666)
            return jsonify({'success': True, 'message': f'File {filename} caricato'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})
    return jsonify({'success': False, 'message': 'Nessun file'})

@app.route('/api/download/<path:filename>')
def api_download(filename):
    filepath = os.path.join(SHARED_DIR, filename)
    if os.path.exists(filepath) and os.path.isfile(filepath):
        return send_file(filepath, as_attachment=True)
    return jsonify({'error': 'File non trovato'}), 404

@app.route('/api/mkdir', methods=['POST'])
def api_mkdir():
    try:
        foldername = request.json.get('foldername')
        folderpath = os.path.join(SHARED_DIR, foldername)
        os.makedirs(folderpath, exist_ok=True)
        os.chmod(folderpath, 0o777)
        return jsonify({'success': True, 'message': f'Cartella creata'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/rename', methods=['POST'])
def api_rename():
    try:
        oldname = request.json.get('oldname')
        newname = request.json.get('newname')
        
        oldpath = os.path.join(SHARED_DIR, oldname)
        newpath = os.path.join(SHARED_DIR, newname)
        
        if not os.path.exists(oldpath):
            return jsonify({'success': False, 'message': 'File non trovato'})
        
        os.rename(oldpath, newpath)
        return jsonify({'success': True, 'message': 'Rinominato con successo'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/delete', methods=['POST'])
def api_delete():
    try:
        filename = request.json.get('filename')
        filepath = os.path.join(SHARED_DIR, filename)
        
        if os.path.isdir(filepath):
            shutil.rmtree(filepath)
        else:
            os.remove(filepath)
        
        return jsonify({'success': True, 'message': f'{filename} eliminato'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/restart', methods=['POST'])
def api_restart():
    try:
        subprocess.run(['service', 'smbd', 'restart'], check=True, timeout=10)
        subprocess.run(['service', 'nmbd', 'restart'], check=True, timeout=10)
        return jsonify({'success': True, 'message': 'Servizi riavviati'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

if __name__ == '__main__':
    print('🚀 Samba Web Admin (Flask) avviato su porta 9090')
    app.run(host='0.0.0.0', port=9090, debug=False)
