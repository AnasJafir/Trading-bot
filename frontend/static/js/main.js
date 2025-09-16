// JavaScript principal pour le Bot de Trading ICT

// Configuration globale
const CONFIG = {
    apiBaseUrl: '/api',
    defaultSymbol: 'BTC-USD',
    defaultTimeframe: '1h',
    refreshInterval: 30000, // 30 secondes
    maxRetries: 3
};

// Variables globales
let refreshTimer = null;
let currentConfig = null;

// Initialisation au chargement de la page
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

// Initialisation de l'application
async function initializeApp() {
    try {
        // Chargement de la configuration
        await loadConfig();
        
        // Configuration des event listeners
        setupEventListeners();
        
        // Initialisation des composants
        initializeComponents();
        
        console.log('Application initialisée avec succès');
    } catch (error) {
        console.error('Erreur lors de l\'initialisation:', error);
        showToast('Erreur lors de l\'initialisation de l\'application', 'error');
    }
}

// Chargement de la configuration
async function loadConfig() {
    try {
        const response = await fetch(`${CONFIG.apiBaseUrl}/config`);
        if (response.ok) {
            currentConfig = await response.json();
            updateConfigUI();
        }
    } catch (error) {
        console.warn('Impossible de charger la configuration:', error);
        currentConfig = {
            broker: { type: 'yahoo' },
            trading: { default_symbol: 'BTC-USD', default_timeframe: '1h' }
        };
    }
}

// Mise à jour de l'interface avec la configuration
function updateConfigUI() {
    if (!currentConfig) return;
    
    // Mise à jour des valeurs par défaut
    const defaultSymbol = currentConfig.trading?.default_symbol || CONFIG.defaultSymbol;
    const defaultTimeframe = currentConfig.trading?.default_timeframe || CONFIG.defaultTimeframe;
    
    // Mise à jour des champs de formulaire
    const symbolInputs = document.querySelectorAll('#symbol, #btSymbol');
    symbolInputs.forEach(input => {
        if (input && !input.value) {
            input.value = defaultSymbol;
        }
    });
    
    const timeframeSelects = document.querySelectorAll('#timeframe, #btTimeframe');
    timeframeSelects.forEach(select => {
        if (select) {
            select.value = defaultTimeframe;
        }
    });
}

// Configuration des event listeners
function setupEventListeners() {
    // Configuration des modales
    setupModals();
    
    // Configuration des formulaires
    setupForms();
    
    // Configuration des boutons
    setupButtons();
}

// Configuration des modales
function setupModals() {
    // Modal de configuration
    const configModal = document.getElementById('configModal');
    if (configModal) {
        configModal.addEventListener('show.bs.modal', function() {
            loadConfigModal();
        });
    }
    
    // Modal de broker
    const brokerModal = document.getElementById('brokerModal');
    if (brokerModal) {
        brokerModal.addEventListener('show.bs.modal', function() {
            loadBrokerModal();
        });
    }
}

// Configuration des formulaires
function setupForms() {
    // Formulaire d'analyse
    const analysisForm = document.getElementById('analysisForm');
    if (analysisForm) {
        analysisForm.addEventListener('submit', handleAnalysisSubmit);
    }
    
    // Formulaire de backtesting
    const backtestForm = document.getElementById('backtestForm');
    if (backtestForm) {
        backtestForm.addEventListener('submit', handleBacktestSubmit);
    }
}

// Configuration des boutons
function setupButtons() {
    // Bouton de configuration
    const configButtons = document.querySelectorAll('[onclick="showConfigModal()"]');
    configButtons.forEach(button => {
        button.addEventListener('click', showConfigModal);
    });
    
    // Bouton de broker
    const brokerButtons = document.querySelectorAll('[onclick="showBrokerModal()"]');
    brokerButtons.forEach(button => {
        button.addEventListener('click', showBrokerModal);
    });
}

// Initialisation des composants
function initializeComponents() {
    // Initialisation des tooltips Bootstrap
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialisation des popovers Bootstrap
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

// Gestion de la soumission du formulaire d'analyse
function handleAnalysisSubmit(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const symbol = formData.get('symbol') || document.getElementById('symbol').value;
    const timeframe = formData.get('timeframe') || document.getElementById('timeframe').value;
    const limit = formData.get('limit') || document.getElementById('limit').value;
    
    // Validation
    if (!symbol) {
        showToast('Veuillez saisir un symbole', 'error');
        return;
    }
    
    // Exécution de l'analyse
    runAnalysis(symbol, timeframe, limit);
}

// Gestion de la soumission du formulaire de backtesting
function handleBacktestSubmit(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const symbol = formData.get('btSymbol') || document.getElementById('btSymbol').value;
    const timeframe = formData.get('btTimeframe') || document.getElementById('btTimeframe').value;
    const startDate = formData.get('btStartDate') || document.getElementById('btStartDate').value;
    const endDate = formData.get('btEndDate') || document.getElementById('btEndDate').value;
    const capital = formData.get('btCapital') || document.getElementById('btCapital').value;
    
    // Validation
    if (!symbol || !startDate || !endDate) {
        showToast('Veuillez remplir tous les champs obligatoires', 'error');
        return;
    }
    
    if (new Date(startDate) >= new Date(endDate)) {
        showToast('La date de début doit être antérieure à la date de fin', 'error');
        return;
    }
    
    // Exécution du backtesting
    runBacktest(symbol, timeframe, startDate, endDate, capital);
}

// Fonction d'analyse
async function runAnalysis(symbol, timeframe, limit) {
    showLoading(true);
    
    try {
        const response = await fetch(`${CONFIG.apiBaseUrl}/analyze/${symbol}?timeframe=${timeframe}&limit=${limit}`);
        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }
        
        // Traitement des résultats
        if (typeof updateDashboard === 'function') {
            updateDashboard(data);
        }
        
        showToast('Analyse terminée avec succès', 'success');
        
    } catch (error) {
        console.error('Erreur lors de l\'analyse:', error);
        showToast('Erreur lors de l\'analyse: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

// Fonction de backtesting
async function runBacktest(symbol, timeframe, startDate, endDate, capital) {
    showLoading(true);
    
    try {
        const strategyParams = {
            fvg_enabled: document.getElementById('enableFVG')?.checked ?? true,
            order_block_enabled: document.getElementById('enableOB')?.checked ?? true,
            liquidity_zone_enabled: document.getElementById('enableLZ')?.checked ?? true,
            risk_per_trade: parseFloat(document.getElementById('riskPerTrade')?.value || 2) / 100
        };
        
        const response = await fetch(`${CONFIG.apiBaseUrl}/backtest`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                symbol: symbol,
                timeframe: timeframe,
                start_date: startDate,
                end_date: endDate,
                strategy_params: strategyParams
            })
        });
        
        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }
        
        // Traitement des résultats
        if (typeof displayResults === 'function') {
            displayResults(data);
        }
        
        showToast('Backtesting terminé avec succès', 'success');
        
    } catch (error) {
        console.error('Erreur lors du backtesting:', error);
        showToast('Erreur lors du backtesting: ' + error.message, 'error');
    } finally {
        showLoading(false);
    }
}

// Affichage de la modale de configuration
function showConfigModal() {
    const modal = new bootstrap.Modal(document.getElementById('configModal'));
    modal.show();
}

// Affichage de la modale de broker
function showBrokerModal() {
    const modal = new bootstrap.Modal(document.getElementById('brokerModal'));
    modal.show();
}

// Chargement de la modale de configuration
function loadConfigModal() {
    if (!currentConfig) return;
    
    const defaultSymbol = currentConfig.trading?.default_symbol || 'BTC-USD';
    const defaultTimeframe = currentConfig.trading?.default_timeframe || '1h';
    const riskPerTrade = currentConfig.trading?.risk_per_trade || 2;
    
    document.getElementById('defaultSymbol').value = defaultSymbol;
    document.getElementById('defaultTimeframe').value = defaultTimeframe;
    document.getElementById('riskPerTrade').value = riskPerTrade;
}

// Chargement de la modale de broker
function loadBrokerModal() {
    if (!currentConfig) return;
    
    const brokerType = currentConfig.broker?.type || 'yahoo';
    const apiKey = currentConfig.broker?.api_key || '';
    const secret = currentConfig.broker?.secret || '';
    const sandbox = currentConfig.broker?.sandbox !== false;
    
    document.getElementById('brokerType').value = brokerType;
    document.getElementById('apiKey').value = apiKey;
    document.getElementById('secret').value = secret;
    document.getElementById('sandboxMode').checked = sandbox;
    
    updateBrokerFields();
}

// Mise à jour des champs du broker
function updateBrokerFields() {
    const brokerType = document.getElementById('brokerType').value;
    const apiKeyField = document.getElementById('apiKeyField');
    const secretField = document.getElementById('secretField');
    
    if (brokerType === 'yahoo') {
        apiKeyField.style.display = 'none';
        secretField.style.display = 'none';
    } else {
        apiKeyField.style.display = 'block';
        secretField.style.display = 'block';
    }
}

// Sauvegarde de la configuration
async function saveConfig() {
    const config = {
        trading: {
            default_symbol: document.getElementById('defaultSymbol').value,
            default_timeframe: document.getElementById('defaultTimeframe').value,
            risk_per_trade: parseFloat(document.getElementById('riskPerTrade').value) / 100
        }
    };
    
    try {
        const response = await fetch(`${CONFIG.apiBaseUrl}/config`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(config)
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            showToast('Configuration sauvegardée avec succès', 'success');
            bootstrap.Modal.getInstance(document.getElementById('configModal')).hide();
            await loadConfig();
        } else {
            throw new Error(data.message || 'Erreur lors de la sauvegarde');
        }
        
    } catch (error) {
        console.error('Erreur lors de la sauvegarde:', error);
        showToast('Erreur lors de la sauvegarde: ' + error.message, 'error');
    }
}

// Sauvegarde de la configuration du broker
async function saveBrokerConfig() {
    const brokerType = document.getElementById('brokerType').value;
    const config = {
        broker: {
            type: brokerType,
            api_key: document.getElementById('apiKey').value,
            secret: document.getElementById('secret').value,
            sandbox: document.getElementById('sandboxMode').checked
        }
    };
    
    try {
        const response = await fetch(`${CONFIG.apiBaseUrl}/config`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(config)
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            showToast('Configuration du broker sauvegardée avec succès', 'success');
            bootstrap.Modal.getInstance(document.getElementById('brokerModal')).hide();
            await loadConfig();
        } else {
            throw new Error(data.message || 'Erreur lors de la sauvegarde');
        }
        
    } catch (error) {
        console.error('Erreur lors de la sauvegarde:', error);
        showToast('Erreur lors de la sauvegarde: ' + error.message, 'error');
    }
}

// Affichage du loading
function showLoading(show) {
    const spinner = document.getElementById('loadingSpinner');
    if (spinner) {
        spinner.style.display = show ? 'block' : 'none';
    }
}

// Affichage des toasts
function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    const toastBody = document.getElementById('toastBody');
    
    if (!toast || !toastBody) return;
    
    toastBody.textContent = message;
    
    // Changement de couleur selon le type
    const toastHeader = toast.querySelector('.toast-header');
    const icon = toastHeader.querySelector('i');
    
    if (icon) {
        icon.className = `bi ${type === 'error' ? 'bi-exclamation-triangle-fill text-danger' : 
                         type === 'success' ? 'bi-check-circle-fill text-success' : 
                         'bi-info-circle-fill text-primary'} me-2`;
    }
    
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
}

// Fonction de formatage des nombres
function formatNumber(number, decimals = 2) {
    return new Intl.NumberFormat('fr-FR', {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    }).format(number);
}

// Fonction de formatage des pourcentages
function formatPercentage(number, decimals = 1) {
    return formatNumber(number, decimals) + '%';
}

// Fonction de formatage des devises
function formatCurrency(amount, currency = 'USD') {
    return new Intl.NumberFormat('fr-FR', {
        style: 'currency',
        currency: currency
    }).format(amount);
}

// Fonction de formatage des dates
function formatDate(date, options = {}) {
    const defaultOptions = {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    };
    
    return new Intl.DateTimeFormat('fr-FR', { ...defaultOptions, ...options }).format(new Date(date));
}

// Fonction de validation des symboles
function validateSymbol(symbol) {
    const symbolRegex = /^[A-Z]{2,10}-[A-Z]{2,10}$/;
    return symbolRegex.test(symbol);
}

// Fonction de validation des timeframes
function validateTimeframe(timeframe) {
    const validTimeframes = ['1m', '5m', '15m', '1h', '4h', '1d'];
    return validTimeframes.includes(timeframe);
}

// Fonction de gestion des erreurs API
function handleApiError(error, context = '') {
    console.error(`Erreur API ${context}:`, error);
    
    let message = 'Une erreur est survenue';
    
    if (error.message) {
        message = error.message;
    } else if (error.status) {
        switch (error.status) {
            case 400:
                message = 'Requête invalide';
                break;
            case 401:
                message = 'Non autorisé';
                break;
            case 403:
                message = 'Accès interdit';
                break;
            case 404:
                message = 'Ressource non trouvée';
                break;
            case 500:
                message = 'Erreur serveur';
                break;
            default:
                message = `Erreur ${error.status}`;
        }
    }
    
    showToast(message, 'error');
}

// Fonction de retry avec backoff exponentiel
async function retryWithBackoff(fn, maxRetries = CONFIG.maxRetries, baseDelay = 1000) {
    for (let i = 0; i < maxRetries; i++) {
        try {
            return await fn();
        } catch (error) {
            if (i === maxRetries - 1) {
                throw error;
            }
            
            const delay = baseDelay * Math.pow(2, i);
            console.log(`Tentative ${i + 1} échouée, retry dans ${delay}ms`);
            await new Promise(resolve => setTimeout(resolve, delay));
        }
    }
}

// Fonction de debounce
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Fonction de throttle
function throttle(func, limit) {
    let inThrottle;
    return function() {
        const args = arguments;
        const context = this;
        if (!inThrottle) {
            func.apply(context, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

// Export des fonctions globales
window.showConfigModal = showConfigModal;
window.showBrokerModal = showBrokerModal;
window.updateBrokerFields = updateBrokerFields;
window.saveConfig = saveConfig;
window.saveBrokerConfig = saveBrokerConfig;
