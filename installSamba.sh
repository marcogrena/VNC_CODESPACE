sudo apt update && sudoapt install -y samba samba-common-bin smbclient
sudo service smbd start
sudo service nmbd start
curl -fsSL https://download.webmin.com/jcameron-key.asc | sudo gpg --dearmor -o /usr/share/keyrings/webmin-archive-keyring.gpg
echo "deb [signed-by=/usr/share/keyrings/webmin-archive-keyring.gpg] https://download.webmin.com/download/repository sarge contrib" | sudo tee /etc/apt/sources.list.d/webmin.list
cd /tmp && wget https://sourceforge.net/projects/webadmin/files/webmin/2.202/webmin_2.202_all.deb
sudo apt install -y /tmp/webmin_2.202_all.deb
sudo service webmin start