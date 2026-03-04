/**
 * Registro e Acompanhamento
 */

let registroEditId = null;
let alunosAptos = [];
const MIN_CHARS_BUSCA = 3;

document.addEventListener('DOMContentLoaded', () => {
    loadRegistros();
    loadAlunosSelect();
    document.getElementById('searchInput')?.addEventListener('input', debounce(loadRegistros, 300));
    document.getElementById('newRegistroBtn')?.addEventListener('click', () => openModal());
    document.getElementById('closeModalBtn')?.addEventListener('click', () => closeModal());
    document.getElementById('cancelBtn')?.addEventListener('click', () => closeModal());
    document.getElementById('registroForm')?.addEventListener('submit', saveRegistro);
    initComboboxAluno();
});

function initComboboxAluno() {
    const input = document.getElementById('studentSelectInput');
    const hidden = document.getElementById('studentSelect');
    const dropdown = document.getElementById('studentDropdown');
    if (!input || !hidden || !dropdown) return;

    input.addEventListener('focus', () => filtrarEExibirDropdown());
    input.addEventListener('input', () => filtrarEExibirDropdown());
    input.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            dropdown.classList.remove('show');
            input.blur();
        } else if (e.key === 'Enter' && dropdown.classList.contains('show')) {
            const first = dropdown.querySelector('li[data-id]');
            if (first) selecionarAluno(parseInt(first.dataset.id), first.textContent.trim());
            e.preventDefault();
        }
    });

    input.addEventListener('blur', () => {
        setTimeout(() => {
            const txt = (input.value || '').trim();
            if (txt && !hidden.value) {
                const label = (a) => a.curso ? `${a.nome} — ${a.curso}` : a.nome;
                const match = alunosAptos.find(a => label(a).trim().toLowerCase() === txt.toLowerCase());
                if (match) selecionarAluno(match.id, label(match));
            }
            dropdown.classList.remove('show');
        }, 200);
    });

    document.addEventListener('click', (e) => {
        if (!input.contains(e.target) && !dropdown.contains(e.target)) {
            dropdown.classList.remove('show');
        }
    });
}

function filtrarEExibirDropdown() {
    const input = document.getElementById('studentSelectInput');
    const hidden = document.getElementById('studentSelect');
    const dropdown = document.getElementById('studentDropdown');
    if (!input || !dropdown) return;
    if (hidden?.disabled) return;

    const q = (input.value || '').trim().toLowerCase();
    const filtrados = alunosAptos.filter(a =>
        a.nome.toLowerCase().includes(q) || (a.curso && a.curso.toLowerCase().includes(q))
    );

    const labelAluno = (a) => a.curso ? `${a.nome} — ${a.curso}` : a.nome;
    dropdown.innerHTML = filtrados.length > 0
        ? filtrados.map(a => `<li role="option" data-id="${a.id}" tabindex="-1">${escapeHtml(labelAluno(a))}</li>`).join('')
        : '<li class="combobox-empty">Nenhum aluno encontrado</li>';

    dropdown.querySelectorAll('li[data-id]').forEach(li => {
        li.addEventListener('click', () => {
            const a = alunosAptos.find(x => x.id === parseInt(li.dataset.id));
            selecionarAluno(parseInt(li.dataset.id), a ? labelAluno(a) : li.textContent.trim());
        });
    });

    dropdown.classList.add('show');
}

function selecionarAluno(id, nome) {
    const input = document.getElementById('studentSelectInput');
    const hidden = document.getElementById('studentSelect');
    const dropdown = document.getElementById('studentDropdown');
    if (input) input.value = nome;
    if (hidden) hidden.value = id;
    if (dropdown) dropdown.classList.remove('show');
    onAlunoSelect();
}

async function loadAlunosSelect() {
    const hidden = document.getElementById('studentSelect');
    const input = document.getElementById('studentSelectInput');
    const dropdown = document.getElementById('studentDropdown');
    if (!hidden) return;
    try {
        const res = await fetch('/api/alunos/aptos-registro');
        if (!res.ok) throw new Error('Erro ao carregar');
        const alunos = await res.json();
        alunosAptos = Array.isArray(alunos) ? alunos : [];
        if (input) input.value = '';
        if (hidden) hidden.value = '';
        if (dropdown) dropdown.classList.remove('show');
    } catch {
        alunosAptos = [];
    }
}

async function loadRegistros() {
    const q = (document.getElementById('searchInput')?.value || '').trim();
    const tbody = document.getElementById('registroTable');
    if (!tbody) return;
    if (q.length < MIN_CHARS_BUSCA) {
        tbody.innerHTML = '<tr><td colspan="8" class="text-center text-muted">Digite pelo menos 3 caracteres para buscar.</td></tr>';
        return;
    }
    try {
        const res = await fetch(`/api/registros?q=${encodeURIComponent(q)}`);
        if (!res.ok) throw new Error('Erro ao carregar');
        const regs = await res.json();
        if (!Array.isArray(regs)) throw new Error('Resposta inválida');

        if (regs.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" class="text-center text-muted">Nenhum registro encontrado.</td></tr>';
            return;
        }

        tbody.innerHTML = regs.map(r => `
        <tr>
            <td>${escapeHtml(r.aluno_nome || '-')}</td>
            <td>${escapeHtml(r.aluno_curso || '-')}</td>
            <td>${formatDate(r.data_matricula)}</td>
            <td>${escapeHtml(r.livro_registro) || '-'}</td>
            <td>${escapeHtml(r.folha_registro) || '-'}</td>
            <td>${formatDate(r.data_emissao_diploma)}</td>
            <td>${escapeHtml(r.numero_registro_diploma) || '-'}</td>
            <td>
                <a href="/registro/${r.id}/imprimir" target="_blank" class="btn btn-sm btn-outline" title="Abrir para imprimir">Imprimir</a>
                <button class="btn btn-sm btn-outline" onclick="editRegistro(${r.id})">Editar</button>
                <button class="btn btn-sm btn-danger" onclick="deleteRegistro(${r.id})">Excluir</button>
            </td>
        </tr>
    `).join('');
    } catch {
        tbody.innerHTML = '<tr><td colspan="8" class="text-center text-muted">Erro ao carregar registros. Tente novamente.</td></tr>';
    }
}

async function onAlunoSelect() {
    const hidden = document.getElementById('studentSelect');
    const alunoId = parseInt(hidden?.value);
    if (!alunoId || registroEditId) return;
    const clearFields = () => {
        document.getElementById('dataMatricula').value = '';
        document.getElementById('livroRegistro').value = '';
        document.getElementById('folhaRegistro').value = '';
        document.getElementById('dataEmissaoDiploma').value = '';
        document.getElementById('numeroRegistroDiploma').value = '';
        document.getElementById('observacoes').value = '';
    };
    try {
        const res = await fetch(`/api/registros?aluno_id=${alunoId}`);
        if (!res.ok) return;
        const regs = await res.json();
        if (!Array.isArray(regs) || regs.length === 0) {
            clearFields();
            return;
        }
        const ultimo = regs[0];
        document.getElementById('dataMatricula').value = ultimo.data_matricula || '';
        document.getElementById('livroRegistro').value = ultimo.livro_registro || '';
        document.getElementById('folhaRegistro').value = ultimo.folha_registro || '';
        document.getElementById('dataEmissaoDiploma').value = ultimo.data_emissao_diploma || '';
        document.getElementById('numeroRegistroDiploma').value = ultimo.numero_registro_diploma || '';
        document.getElementById('observacoes').value = ultimo.observacoes || '';
    } catch {
        clearFields();
    }
}

async function openModal(reg = null) {
    registroEditId = reg?.id || null;
    const f = document.getElementById('registroForm');
    const input = document.getElementById('studentSelectInput');
    const hidden = document.getElementById('studentSelect');
    f.reset();
    if (input) input.disabled = false;
    if (hidden) hidden.disabled = false;
    if (!reg) await loadAlunosSelect();
    if (reg) {
        if (input) {
            const label = reg.aluno_curso ? `${reg.aluno_nome} — ${reg.aluno_curso}` : (reg.aluno_nome || '');
            input.value = label;
            input.disabled = true;
        }
        if (hidden) {
            hidden.value = reg.aluno_id;
            hidden.disabled = true;
        }
        document.getElementById('dataMatricula').value = reg.data_matricula;
        document.getElementById('livroRegistro').value = reg.livro_registro || '';
        document.getElementById('folhaRegistro').value = reg.folha_registro || '';
        document.getElementById('dataEmissaoDiploma').value = reg.data_emissao_diploma || '';
        document.getElementById('numeroRegistroDiploma').value = reg.numero_registro_diploma || '';
        document.getElementById('observacoes').value = reg.observacoes || '';
    }
    showModal('registroModal');
}

function closeModal() {
    registroEditId = null;
    const input = document.getElementById('studentSelectInput');
    const hidden = document.getElementById('studentSelect');
    const dropdown = document.getElementById('studentDropdown');
    if (input) input.disabled = false;
    if (hidden) hidden.disabled = false;
    if (dropdown) dropdown.classList.remove('show');
    hideModal('registroModal');
}

async function editRegistro(id) {
    try {
        const res = await fetch(`/api/registros/${id}`);
        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            showToast(err.erro || 'Erro ao carregar registro.', 'error');
            return;
        }
        const reg = await res.json();
        openModal(reg);
    } catch (err) {
        showToast('Erro ao carregar registro. Tente novamente.', 'error');
    }
}

async function deleteRegistro(id) {
    if (!confirm('Excluir este registro?')) return;
    const res = await fetch(`/api/registros/${id}`, { method: 'DELETE' });
    if (res.ok) {
        showToast('Registro excluído.');
        loadRegistros();
    } else {
        showToast('Erro ao excluir.', 'error');
    }
}

async function saveRegistro(e) {
    e.preventDefault();
    const f = e.target;
    const alunoId = parseInt((f.studentSelect || f.querySelector('#studentSelect'))?.value);
    if (!alunoId) {
        showToast('Selecione um aluno.', 'error');
        return;
    }
    if (!validarData(f.dataMatricula.value, { obrigatorio: true, naoFutura: true })) {
        showToast('Data de matrícula inválida ou futura.', 'error');
        return;
    }
    if (f.dataEmissaoDiploma?.value && !validarData(f.dataEmissaoDiploma.value, { naoFutura: true })) {
        showToast('Data de emissão do diploma inválida ou futura.', 'error');
        return;
    }
    const btn = f.querySelector('button[type="submit"]');
    if (btn) btn.disabled = true;
    try {
        const data = {
            aluno_id: alunoId,
            data_matricula: f.dataMatricula.value,
            livro_registro: f.livroRegistro.value.trim() || null,
            folha_registro: f.folhaRegistro.value.trim() || null,
            data_emissao_diploma: f.dataEmissaoDiploma.value || null,
            numero_registro_diploma: f.numeroRegistroDiploma.value.trim() || null,
            observacoes: f.observacoes.value.trim() || null
        };

        const url = registroEditId ? `/api/registros/${registroEditId}` : '/api/registros';
        const method = registroEditId ? 'PUT' : 'POST';
        const res = await fetch(url, {
            method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });

        if (res.ok) {
            showToast(registroEditId ? 'Registro atualizado!' : 'Registro salvo!');
            closeModal();
            loadRegistros();
        } else {
            const err = await res.json().catch(() => ({}));
            showToast(err.erro || 'Erro ao salvar.', 'error');
        }
    } catch (e) {
        showToast('Erro ao salvar. Tente novamente.', 'error');
    } finally {
        if (btn) btn.disabled = false;
    }
}
