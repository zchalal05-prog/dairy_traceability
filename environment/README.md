# Dairy Traceability - Environnement de developpement

## 1. Prerequis

- Docker Desktop demarre
- Git
- Visual Studio Code
- Extension Dev Containers
- WSL2 pour Windows

## 2. Preparation sur la machine locale

Executer dans Git Bash :

```bash
git clone https://github.com/zchalal05-prog/dairy_traceability.git

git clone https://github.com/frappe/frappe_docker.git

cd frappe_docker

git checkout fb59606e4559f37d12cea0e140e149550b2f7d5e

mkdir -p .devcontainer

cp ../dairy_traceability/environment/.devcontainer/* .devcontainer/

cp ../dairy_traceability/environment/apps-v15.json development/

cp ../dairy_traceability/environment/installer.py development/

cp ../dairy_traceability/environment/setup.sh development/

code .
```

## 3. Ouvrir le Dev Container

Dans VS Code :

- Appuyer sur Ctrl+Shift+P
- Selectionner Dev Containers: Reopen in Container
- Attendre le demarrage des conteneurs

## 4. Nouvelle installation

Dans le terminal du Dev Container :

```bash
cd /workspace/development
bash setup.sh
```

Ne pas executer setup.sh si frappe-bench existe deja.

## 5. Demarrer ERPNext

```bash
cd /workspace/development/frappe-bench
bench start
```

URL : http://dairy.localhost:8000

Utilisateur : Administrator

Mot de passe local : admin

## 6. Travailler sur sa branche

```bash
cd /workspace/development/frappe-bench/apps/dairy_traceability
git fetch origin
git branch -a
```

Chaque membre travaille sur sa propre branche.

## 7. Recuperer les modifications communes

Depuis sa branche de travail :

```bash
git fetch origin
git merge origin/main
cd /workspace/development/frappe-bench
bench --site dairy.localhost migrate
bench --site dairy.localhost clear-cache
```

## 8. Regles communes

- Ne jamais modifier directement le code ERPNext ou Frappe.
- Developper dans dairy_traceability.
- Ne pas partager les mots de passe personnels.
- Ne pas envoyer la base de donnees sur GitHub.
- Chaque membre possede sa propre base locale.
- Consulter versions.txt pour les versions de reference.

## 9. Limites actuelles

Le script installe les branches version-15.
Les commits exacts de Frappe et ERPNext restent a imposer.
Une nouvelle installation complete reste a tester.
MariaDB 11.8 genere un avertissement de compatibilite.
Les mots de passe fournis sont reserves au developpement local.
