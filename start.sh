#!/bin/bash

# Couleurs pour l'affichage
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Fonction d'affichage de la bannière
print_banner() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║                    Bot de Trading ICT                        ║"
    echo "║              Inner Circle Trader Analysis                    ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

# Fonction de vérification de Python
check_python() {
    echo -e "${YELLOW}🐍 Vérification de Python...${NC}"
    
    if command -v python3 &> /dev/null; then
        PYTHON_CMD="python3"
    elif command -v python &> /dev/null; then
        PYTHON_CMD="python"
    else
        echo -e "${RED}❌ Python n'est pas installé${NC}"
        echo -e "${YELLOW}💡 Installez Python depuis https://python.org${NC}"
        exit 1
    fi
    
    # Vérification de la version
    VERSION=$($PYTHON_CMD --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
    MAJOR=$(echo $VERSION | cut -d'.' -f1)
    MINOR=$(echo $VERSION | cut -d'.' -f2)
    
    if [ "$MAJOR" -lt 3 ] || ([ "$MAJOR" -eq 3 ] && [ "$MINOR" -lt 8 ]); then
        echo -e "${RED}❌ Python $VERSION détecté${NC}"
        echo -e "${YELLOW}⚠️  Python 3.8 ou supérieur requis${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}✅ Python $VERSION - OK${NC}"
}

# Fonction de vérification des dépendances
check_dependencies() {
    echo -e "${YELLOW}📦 Vérification des dépendances...${NC}"
    
    $PYTHON_CMD -c "import flask, pandas, numpy, requests, matplotlib, ta, ccxt, backtrader, yfinance, yaml" 2>/dev/null
    if [ $? -ne 0 ]; then
        echo -e "${YELLOW}⚠️  Certaines dépendances sont manquantes${NC}"
        echo -e "${YELLOW}🔄 Installation automatique...${NC}"
        $PYTHON_CMD install.py
        if [ $? -ne 0 ]; then
            echo -e "${RED}❌ Échec de l'installation${NC}"
            exit 1
        fi
    fi
    
    echo -e "${GREEN}✅ Dépendances OK${NC}"
}

# Fonction de démarrage de l'application
start_app() {
    echo -e "${GREEN}✅ Démarrage de l'application...${NC}"
    echo
    echo -e "${BLUE}🌐 L'interface web sera disponible sur: http://127.0.0.1:5000${NC}"
    echo -e "${YELLOW}⏹️  Appuyez sur Ctrl+C pour arrêter l'application${NC}"
    echo
    
    $PYTHON_CMD run.py
}

# Fonction de nettoyage à la sortie
cleanup() {
    echo
    echo -e "${YELLOW}👋 Application arrêtée${NC}"
    exit 0
}

# Configuration du signal de nettoyage
trap cleanup SIGINT SIGTERM

# Fonction principale
main() {
    print_banner
    check_python
    check_dependencies
    start_app
}

# Exécution
main
