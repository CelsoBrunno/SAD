/**
 * Relatórios
 */

document.addEventListener('DOMContentLoaded', () => {
    loadResumo();
    loadPorCurso();
    loadPorTurma();
});

async function loadResumo() {
    try {
        const res = await fetch('/api/relatorios/resumo');
        if (!res.ok) throw new Error('Erro ao carregar');
        const data = await res.json();
        document.getElementById('totalStudents').textContent = data.total;
        document.getElementById('activeStudents').textContent = data.ativos;
        document.getElementById('completedStudents').textContent = data.concluidos;
        document.getElementById('dropoutStudents').textContent = data.evadidos;
    } catch (e) {
        ['totalStudents', 'activeStudents', 'completedStudents', 'dropoutStudents'].forEach(id => {
            const el = document.getElementById(id);
            if (el) el.textContent = '—';
        });
        if (typeof showToast === 'function') showToast('Erro ao carregar resumo.', 'error');
    }
}

async function loadPorCurso() {
    try {
        const res = await fetch('/api/relatorios/por-curso');
        if (!res.ok) throw new Error('Erro ao carregar');
        const rows = await res.json();
        const tbody = document.getElementById('courseTable');
        if (!tbody) return;

        if (rows.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted">Nenhum dado.</td></tr>';
            return;
        }

        tbody.innerHTML = rows.map(r => `
        <tr>
            <td>${escapeHtml(r.curso)}</td>
            <td>${r.total}</td>
            <td>${r.ativos}</td>
            <td>${r.concluidos}</td>
            <td>${r.evadidos}</td>
        </tr>
    `).join('');
    } catch (e) {
        const tbody = document.getElementById('courseTable');
        if (tbody) tbody.innerHTML = '<tr><td colspan="5" class="text-center text-danger">Erro ao carregar.</td></tr>';
        if (typeof showToast === 'function') showToast('Erro ao carregar por curso.', 'error');
    }
}

async function loadPorTurma() {
    try {
        const res = await fetch('/api/relatorios/por-turma');
        if (!res.ok) throw new Error('Erro ao carregar');
        const rows = await res.json();
        const tbody = document.getElementById('classTable');
        if (!tbody) return;

        if (rows.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted">Nenhum dado.</td></tr>';
            return;
        }

        tbody.innerHTML = rows.map(r => `
        <tr>
            <td>${escapeHtml(r.turma)}</td>
            <td>${r.total}</td>
            <td>${r.ativos}</td>
            <td>${r.concluidos}</td>
            <td>${r.evadidos}</td>
        </tr>
    `).join('');
    } catch (e) {
        const tbody = document.getElementById('classTable');
        if (tbody) tbody.innerHTML = '<tr><td colspan="5" class="text-center text-danger">Erro ao carregar.</td></tr>';
        if (typeof showToast === 'function') showToast('Erro ao carregar por turma.', 'error');
    }
}
