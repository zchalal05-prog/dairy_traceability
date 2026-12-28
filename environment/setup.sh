#!/usr/bin/env bash

set -e

cd /workspace/development

if [ -d frappe-bench ]; then
    echo "Un environnement frappe-bench existe deja."
    echo "Installation annulee pour proteger les donnees."
    exit 1
fi

echo "Configuration de Python..."
pyenv local 3.12.16

echo "Configuration de Node.js..."
export NVM_DIR="$HOME/.nvm"
source "$NVM_DIR/nvm.sh"

nvm install 20.20.2
nvm use 20.20.2
nvm alias default 20.20.2

npm install -g yarn@1.22.22

echo "Installation de Frappe et ERPNext..."

python installer.py \
    --apps-json apps-v15.json \
    --frappe-branch version-15 \
    --bench-name frappe-bench \
    --site-name dairy.localhost \
    --py-version 3.12.16 \
    --node-version 20.20.2 \
    --admin-password admin \
    --db-type mariadb

cd frappe-bench

echo "Installation de Dairy Traceability..."

bench get-app --branch main \
    https://github.com/zchalal05-prog/dairy_traceability.git

bench --site dairy.localhost install-app dairy_traceability

bench --site dairy.localhost set-config developer_mode 1

bench --site dairy.localhost migrate
bench --site dairy.localhost clear-cache

echo "Installation terminee."
bench version
bench --site dairy.localhost list-apps

echo "Pour demarrer ERPNext : bench start"
echo "URL : http://dairy.localhost:8000"
