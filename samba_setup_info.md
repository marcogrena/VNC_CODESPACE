# Configurazione Samba Server e Webmin

## ✅ Installazione Completata

### Samba Server
- **Stato**: ✅ Attivo e in esecuzione
- **Servizi**: 
  - `smbd` (SMB/CIFS daemon) - attivo
  - `nmbd` (NetBIOS name server) - attivo

### Webmin (Interfaccia Web)
- **Stato**: ✅ Attivo e in esecuzione
- **URL di accesso**: https://localhost:10000
- **Porta**: 10000
- **Processo**: PID 20793

## 🔐 Come Accedere

### Accesso a Webmin
1. Apri un browser e vai a: `https://localhost:10000`
2. Accedi con le credenziali del tuo utente Linux corrente
3. Per gestire Samba, vai su: **Servers** → **Samba Windows File Sharing**

### Creazione di un utente Samba
Per permettere l'accesso alle condivisioni Samba, devi creare utenti Samba:

```bash
# Crea un utente Samba (deve esistere come utente Linux)
sudo smbpasswd -a codespace

# Abilita l'utente
sudo smbpasswd -e codespace
```

## 📁 Esempio: Creare una Condivisione

### Metodo 1: Tramite Webmin
1. Accedi a Webmin
2. Vai su **Servers** → **Samba Windows File Sharing**
3. Clicca su **Create a new file share**
4. Configura la condivisione

### Metodo 2: Manuale (modifica /etc/samba/smb.conf)
```bash
# Aggiungi alla fine del file /etc/samba/smb.conf:
[shared]
   comment = Cartella Condivisa
   path = /home/shared
   browseable = yes
   read only = no
   guest ok = no
   valid users = username

# Poi riavvia Samba:
sudo service smbd restart
sudo service nmbd restart
```

## 🔧 Comandi Utili

```bash
# Verificare lo stato dei servizi
sudo service smbd status
sudo service nmbd status
sudo service webmin status

# Riavviare i servizi
sudo service smbd restart
sudo service nmbd restart

# Testare la configurazione
sudo testparm

# Vedere le condivisioni attive
smbclient -L localhost -N

# Vedere gli utenti Samba
sudo pdbedit -L
```

## 🌐 Accesso alla Condivisione

### Da Windows
```
\\<indirizzo-ip>\shared
```

### Da Linux
```bash
smbclient //localhost/shared -U codespace
```

### Da macOS
1. Finder → Vai → Connetti al server
2. Inserisci: `smb://<indirizzo-ip>/shared`

## 📝 File di Configurazione Principali
- Configurazione Samba: `/etc/samba/smb.conf`
- Log Samba: `/var/log/samba/`
- Configurazione Webmin: `/etc/webmin/`

## ⚠️ Note sulla Sicurezza
- Webmin usa HTTPS sulla porta 10000
- Cambia la password predefinita dopo il primo accesso
- Configura il firewall se necessario
- Usa password forti per gli utenti Samba
