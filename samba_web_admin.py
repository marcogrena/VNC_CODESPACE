#!/usr/bin/env python3
"""
Samba Web Admin - Interfaccia web semplice per gestire Samba
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import subprocess
import json
import urllib.parse
import os
import cgi
from datetime import datetime

SHARED_DIR = '/home/shared'

class SambaAdminHandler(BaseHTTPRequestHandler):
    
    def _set_headers(self, content_type='text/html'):
        self.send_response(200)
        self.send_header('Content-type', content_type)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
    
    def _get_shares(self):
        """Ottieni lista delle condivisioni"""
        try:
            result = subprocess.run(['testparm', '-s', '--section-name'], 
                                  capture_output=True, text=True, timeout=5)
            shares = [s.strip() for s in result.stdout.split('\n') if s.strip() and 
                     s not in ['global', 'printers', 'print$']]
            return shares
        except:
            return []
    
    def _get_users(self):
        """Ottieni lista utenti Samba"""
        try:
            result = subprocess.run(['pdbedit', '-L'], 
                                  capture_output=True, text=True, timeout=5)
            users = []
            for line in result.stdout.split('\n'):
                if ':' in line:
                    users.append(line.split(':')[0])
            return users
        except Exception as e:
            print(f"Error getting users: {e}")
            return []
    
    def _get_service_status(self):
        """Ottieni stato servizi"""
        status = {}
        for service in ['smbd', 'nmbd']:
            try:
                result = subprocess.run(['service', service, 'status'], 
                                      capture_output=True, text=True, timeout=5)
                status[service] = 'running' if 'running' in result.stdout else 'stopped'
            except Exception as e:
                print(f"Error checking {service}: {e}")
                status[service] = 'unknown'
        return status
    
    def _get_files(self):
        """Ottieni lista file nella cartella condivisa"""
        files = []
        try:
            if os.path.exists(SHARED_DIR):
                for item in os.listdir(SHARED_DIR):
                    path = os.path.join(SHARED_DIR, item)
                    stat = os.stat(path)
                    files.append({
                        'name': item,
                        'size': stat.st_size,
                        'modified': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
                        'is_dir': os.path.isdir(path)
                    })
        except Exception as e:
            print(f"Error reading files: {e}")
        return files
    
    def do_GET(self):
        if self.path == '/':
            self._serve_main_page()
        elif self.path == '/api/status':
            self._api_status()
        elif self.path == '/api/shares':
            self._api_shares()
        elif self.path == '/api/users':
            self._api_users()
        elif self.path == '/api/files':
            self._api_files()
        elif self.path.startswith('/api/download/'):
            self._api_download()
        else:
            self.send_error(404)
    
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length).decode('utf-8')
        
        if self.path == '/api/restart':
            self._api_restart()
        elif self.path == '/api/add_user':
            self._api_add_user(post_data)
        elif self.path == '/api/config':
            self._api_get_config()
        elif self.path == '/api/upload':
            self._api_upload()
        elif self.path == '/api/delete':
            self._api_delete(post_data)
        else:
            self.send_error(404)
    
    def _serve_main_page(self):
        self._set_headers()
        html = """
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
        .code {
            background: #f4f4f4;
            padding: 15px;
            border-radius: 5px;
            font-family: 'Courier New', monospace;
            font-size: 13px;
            overflow-x: auto;
            margin: 10px 0;
        }
        .info { background: #d1ecf1; padding: 15px; border-radius: 5px; margin: 15px 0; border-left: 4px solid #17a2b8; }
        .loading { text-align: center; padding: 20px; color: #666; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🗂️ Samba Web Admin</h1>
        <p style="color: #666; margin-bottom: 20px;">Interfaccia di gestione per Samba Server</p>
        
        <div class="status-grid" id="statusGrid">
            <div class="card">
                <h3>Servizio SMB</h3>
                <p id="smbd-status" class="loading">Caricamento...</p>
            </div>
            <div class="card">
                <h3>Servizio NetBIOS</h3>
                <p id="nmbd-status" class="loading">Caricamento...</p>
            </div>
            <div class="card">
                <h3>Utenti Samba</h3>
                <p id="user-count" class="loading">Caricamento...</p>
            </div>
            <div class="card">
                <h3>Condivisioni</h3>
                <p id="share-count" class="loading">Caricamento...</p>
            </div>
        </div>

        <button class="btn btn-success" onclick="restartServices()">🔄 Riavvia Servizi</button>
        <button class="btn" onclick="refreshData()">🔃 Aggiorna Dati</button>

        <h2>� File Condivisi (/home/shared)</h2>
        <div style="margin: 15px 0;">
            <input type="file" id="fileInput" style="display: none;" onchange="uploadFile()">
            <button class="btn btn-success" onclick="document.getElementById('fileInput').click()">📤 Carica File</button>
            <button class="btn" onclick="refreshFiles()">🔃 Aggiorna File</button>
        </div>
        <div id="files-list" class="loading">Caricamento...</div>

        <h2>�📁 Condivisioni Attive</h2>
        <div id="shares-list" class="loading">Caricamento...</div>

        <h2>👥 Utenti Samba</h2>
        <div id="users-list" class="loading">Caricamento...</div>

        <h2>📝 Configurazione</h2>
        <div class="info">
            <strong>File di configurazione:</strong> <code>/etc/samba/smb.conf</code><br>
            <strong>Directory log:</strong> <code>/var/log/samba/</code>
        </div>
        <button class="btn" onclick="showConfig()">📄 Mostra Configurazione</button>
        <div id="config-display"></div>

        <h2>💡 Comandi Utili</h2>
        <div class="code">
# Aggiungi utente Samba
sudo smbpasswd -a username

# Abilita utente
sudo smbpasswd -e username

# Testa configurazione
sudo testparm

# Vedi connessioni attive
sudo smbstatus

# Riavvia servizi
sudo service smbd restart
sudo service nmbd restart
        </div>
    </div>

    <script>
        async function fetchData() {
            try {
                const [status, shares, users, files] = await Promise.all([
                    fetch('/api/status').then(r => r.json()),
                    fetch('/api/shares').then(r => r.json()),
                    fetch('/api/users').then(r => r.json()),
                    fetch('/api/files').then(r => r.json())
                ]);

                // Update status
                document.getElementById('smbd-status').innerHTML = 
                    `<span class="status-${status.smbd}">${status.smbd.toUpperCase()}</span>`;
                document.getElementById('nmbd-status').innerHTML = 
                    `<span class="status-${status.nmbd}">${status.nmbd.toUpperCase()}</span>`;
                
                // Update counts
                document.getElementById('user-count').textContent = users.length + ' utenti';
                document.getElementById('share-count').textContent = shares.length + ' condivisioni';

                // Update files list
                if (files.length > 0) {
                    document.getElementById('files-list').innerHTML = `
                        <table>
                            <thead>
                                <tr>
                                    <th>Nome File</th>
                                    <th>Dimensione</th>
                                    <th>Modificato</th>
                                    <th>Azioni</th>
                                </tr>
                            </thead>
                            <tbody>${files.map(f => `
                                <tr>
                                    <td>${f.is_dir ? '📁' : '📄'} ${f.name}</td>
                                    <td>${formatBytes(f.size)}</td>
                                    <td>${f.modified}</td>
                                    <td>
                                        ${!f.is_dir ? `<button class="btn" style="padding: 5px 10px;" onclick="downloadFile('${f.name}')">⬇️</button>` : ''}
                                        <button class="btn btn-danger" style="padding: 5px 10px;" onclick="deleteFile('${f.name}')">🗑️</button>
                                    </td>
                                </tr>
                            `).join('')}</tbody>
                        </table>`;
                } else {
                    document.getElementById('files-list').innerHTML = 
                        '<p style="color: #666;">Nessun file nella cartella condivisa</p>';
                }

                // Update shares list
                if (shares.length > 0) {
                    document.getElementById('shares-list').innerHTML = `
                        <table>
                            <thead><tr><th>Nome Condivisione</th></tr></thead>
                            <tbody>${shares.map(s => `<tr><td>${s}</td></tr>`).join('')}</tbody>
                        </table>`;
                } else {
                    document.getElementById('shares-list').innerHTML = 
                        '<p style="color: #666;">Nessuna condivisione configurata</p>';
                }

                // Update users list
                if (users.length > 0) {
                    document.getElementById('users-list').innerHTML = `
                        <table>
                            <thead><tr><th>Username</th></tr></thead>
                            <tbody>${users.map(u => `<tr><td>${u}</td></tr>`).join('')}</tbody>
                        </table>`;
                } else {
                    document.getElementById('users-list').innerHTML = 
                        '<p style="color: #666;">Nessun utente configurato</p>';
                }
            } catch (error) {
                console.error('Error fetching data:', error);
            }
        }

        function formatBytes(bytes) {
            if (bytes === 0) return '0 Bytes';
            const k = 1024;
            const sizes = ['Bytes', 'KB', 'MB', 'GB'];
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
        }

        async function uploadFile() {
            const fileInput = document.getElementById('fileInput');
            const file = fileInput.files[0];
            if (!file) return;

            const formData = new FormData();
            formData.append('file', file);

            try {
                const response = await fetch('/api/upload', {
                    method: 'POST',
                    body: formData
                });
                const result = await response.json();
                alert(result.message || 'File caricato con successo');
                fileInput.value = '';
                refreshFiles();
            } catch (error) {
                alert('Errore nel caricamento del file');
            }
        }

        async function downloadFile(filename) {
            window.location.href = `/api/download/${encodeURIComponent(filename)}`;
        }

        async function deleteFile(filename) {
            if (confirm(`Eliminare il file "${filename}"?`)) {
                try {
                    const response = await fetch('/api/delete', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ filename: filename })
                    });
                    const result = await response.json();
                    alert(result.message || 'File eliminato');
                    refreshFiles();
                } catch (error) {
                    alert('Errore nell\'eliminazione del file');
                }
            }
        }

        async function refreshFiles() {
            const files = await fetch('/api/files').then(r => r.json());
            // Trigger update with cached data
            fetchData();
        }

        async function restartServices() {
            if (confirm('Riavviare i servizi Samba?')) {
                try {
                    const response = await fetch('/api/restart', { method: 'POST' });
                    const result = await response.json();
                    alert(result.message || 'Servizi riavviati con successo');
                    fetchData();
                } catch (error) {
                    alert('Errore nel riavvio dei servizi');
                }
            }
        }

        async function showConfig() {
            try {
                const response = await fetch('/api/config', { method: 'POST' });
                const result = await response.json();
                document.getElementById('config-display').innerHTML = 
                    `<div class="code" style="margin-top: 15px;">${result.config}</div>`;
            } catch (error) {
                alert('Errore nel caricamento della configurazione');
            }
        }

        function refreshData() {
            fetchData();
        }

        // Load data on page load
        fetchData();
        
        // Auto-refresh every 30 seconds
        setInterval(fetchData, 30000);
    </script>
</body>
</html>
        """
        self.wfile.write(html.encode())
    
    def _api_status(self):
        self._set_headers('application/json')
        status = self._get_service_status()
        self.wfile.write(json.dumps(status).encode())
    
    def _api_shares(self):
        self._set_headers('application/json')
        shares = self._get_shares()
        self.wfile.write(json.dumps(shares).encode())
    
    def _api_users(self):
        self._set_headers('application/json')
        users = self._get_users()
        self.wfile.write(json.dumps(users).encode())
    
    def _api_files(self):
        self._set_headers('application/json')
        files = self._get_files()
        self.wfile.write(json.dumps(files).encode())
    
    def _api_download(self):
        """Download file dalla cartella condivisa"""
        filename = urllib.parse.unquote(self.path.split('/')[-1])
        filepath = os.path.join(SHARED_DIR, filename)
        
        if not os.path.exists(filepath) or not os.path.isfile(filepath):
            self.send_error(404)
            return
        
        try:
            self.send_response(200)
            self.send_header('Content-type', 'application/octet-stream')
            self.send_header('Content-Disposition', f'attachment; filename="{filename}"')
            self.end_headers()
            
            with open(filepath, 'rb') as f:
                self.wfile.write(f.read())
        except Exception as e:
            print(f"Download error: {e}")
            self.send_error(500)
    
    def _api_restart(self):
        self._set_headers('application/json')
        try:
            subprocess.run(['service', 'smbd', 'restart'], check=True, timeout=10)
            subprocess.run(['service', 'nmbd', 'restart'], check=True, timeout=10)
            self.wfile.write(json.dumps({'success': True, 'message': 'Servizi riavviati'}).encode())
        except Exception as e:
            print(f"Restart error: {e}")
            self.wfile.write(json.dumps({'success': False, 'message': 'Errore nel riavvio'}).encode())
    
    def _api_upload(self):
        """Carica file nella cartella condivisa"""
        try:
            content_type = self.headers['content-type']
            if 'multipart/form-data' not in content_type:
                self._set_headers('application/json')
                self.wfile.write(json.dumps({'success': False, 'message': 'Formato non valido'}).encode())
                return
            
            form = cgi.FieldStorage(
                fp=self.rfile,
                headers=self.headers,
                environ={'REQUEST_METHOD': 'POST'}
            )
            
            if 'file' not in form:
                self._set_headers('application/json')
                self.wfile.write(json.dumps({'success': False, 'message': 'Nessun file'}).encode())
                return
            
            fileitem = form['file']
            if not fileitem.filename:
                self._set_headers('application/json')
                self.wfile.write(json.dumps({'success': False, 'message': 'Nome file vuoto'}).encode())
                return
            
            filename = os.path.basename(fileitem.filename)
            filepath = os.path.join(SHARED_DIR, filename)
            
            with open(filepath, 'wb') as f:
                f.write(fileitem.file.read())
            
            os.chmod(filepath, 0o666)
            
            self._set_headers('application/json')
            self.wfile.write(json.dumps({'success': True, 'message': f'File {filename} caricato'}).encode())
        except Exception as e:
            print(f"Upload error: {e}")
            self._set_headers('application/json')
            self.wfile.write(json.dumps({'success': False, 'message': str(e)}).encode())
    
    def _api_delete(self, post_data):
        """Elimina file dalla cartella condivisa"""
        try:
            data = json.loads(post_data)
            filename = data.get('filename')
            
            if not filename:
                self._set_headers('application/json')
                self.wfile.write(json.dumps({'success': False, 'message': 'Nome file mancante'}).encode())
                return
            
            filepath = os.path.join(SHARED_DIR, filename)
            
            if not os.path.exists(filepath):
                self._set_headers('application/json')
                self.wfile.write(json.dumps({'success': False, 'message': 'File non trovato'}).encode())
                return
            
            if os.path.isdir(filepath):
                import shutil
                shutil.rmtree(filepath)
            else:
                os.remove(filepath)
            
            self._set_headers('application/json')
            self.wfile.write(json.dumps({'success': True, 'message': f'{filename} eliminato'}).encode())
        except Exception as e:
            print(f"Delete error: {e}")
            self._set_headers('application/json')
            self.wfile.write(json.dumps({'success': False, 'message': str(e)}).encode())
    
    def _api_get_config(self):
        self._set_headers('application/json')
        try:
            with open('/etc/samba/smb.conf', 'r') as f:
                config = f.read()
            self.wfile.write(json.dumps({'config': config}).encode())
        except:
            self.wfile.write(json.dumps({'config': 'Errore lettura configurazione'}).encode())

def run_server(port=9090):
    server_address = ('', port)
    httpd = HTTPServer(server_address, SambaAdminHandler)
    print(f'🚀 Samba Web Admin avviato su porta {port}')
    print(f'📱 Accedi a: http://localhost:{port}')
    httpd.serve_forever()

if __name__ == '__main__':
    run_server()
