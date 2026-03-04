/**
 * Utilitários compartilhados - Sistema de Controle Documental
 */

function debounce(fn, ms) {
    let t;
    return (...args) => {
        clearTimeout(t);
        t = setTimeout(() => fn(...args), ms);
    };
}

function escapeHtml(s) {
    if (!s) return '';
    const d = document.createElement('div');
    d.textContent = s;
    return d.innerHTML;
}

function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    if (!toast) return;
    toast.textContent = message;
    toast.className = `toast show ${type}`;
    setTimeout(() => toast.classList.remove('show'), 3000);
}

function hideModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) modal.classList.remove('show');
}

function showModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) modal.classList.add('show');
}

function formatCPF(cpf) {
    if (!cpf) return '';
    const n = cpf.replace(/\D/g, '');
    return n.length === 11 ? n.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4') : cpf;
}

function validarCPF(cpf) {
    const n = (cpf || '').replace(/\D/g, '');
    if (n.length !== 11) return false;
    if (/^(\d)\1{10}$/.test(n)) return false;
    const calcDv = (digs) => {
        let s = 0;
        for (let i = 0; i < digs.length; i++) s += parseInt(digs[i]) * (digs.length + 1 - i);
        const r = s % 11;
        return r < 2 ? 0 : 11 - r;
    };
    return parseInt(n[9]) === calcDv(n.slice(0, 9)) && parseInt(n[10]) === calcDv(n.slice(0, 10));
}

function formatDate(dateStr) {
    if (!dateStr) return '-';
    try {
        const d = new Date(dateStr);
        return d.toLocaleDateString('pt-BR');
    } catch {
        return dateStr;
    }
}

function validarData(str, opts = {}) {
    if (!str || !str.trim()) return opts.obrigatorio ? false : true;
    const d = new Date(str);
    if (isNaN(d.getTime())) return false;
    const hoje = new Date();
    hoje.setHours(23, 59, 59, 999);
    if (opts.naoFutura && d > hoje) return false;
    if (opts.naoPassada && d < new Date(1900, 0, 1)) return false;
    return true;
}
