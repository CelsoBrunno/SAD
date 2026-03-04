/**
 * Controle de Documentos
 */

const DOC_CAMPOS = ['certidao', 'rg', 'cpf', 'endereco', 'foto', 'historico', 'certificado'];

const MIN_CHARS_BUSCA = 3;

document.addEventListener('DOMContentLoaded', () => {
    loadDocumentos();
    loadAlunosSelect();
    document.getElementById('searchInput')?.addEventListener('input', debounce(loadDocumentos, 300));
    document.getElementById('closeModalBtn')?.addEventListener('click', () => closeModal());
    document.getElementById('cancelBtn')?.addEventListener('click', () => closeModal());
    document.getElementById('docForm')?.addEventListener('submit', saveDoc);
    document.getElementById('marcarTodosDocs')?.addEventListener('click', () => setAllDocsCheckboxes(true));
    document.getElementById('desmarcarTodosDocs')?.addEventListener('click', () => setAllDocsCheckboxes(false));
});

function setAllDocsCheckboxes(checked) {
    document.querySelectorAll('#docForm input[name="docs"]').forEach(cb => {
        if (cb.value !== 'diploma') cb.checked = checked;
    });
}

async function loadAlunosSelect() {
    const sel = document.getElementById('studentSelect');
    if (!sel) return;
    try {
        const res = await fetch('/api/alunos');
        if (!res.ok) throw new Error('Erro ao carregar');
        const alunos = await res.json();
        const labelAluno = (a) => a.curso ? `${a.nome} — ${a.curso}` : a.nome;
        sel.innerHTML = '<option value="">Selecione um aluno...</option>' +
            (Array.isArray(alunos) ? alunos : []).map(a => `<option value="${a.id}">${escapeHtml(labelAluno(a))}</option>`).join('');
    } catch {
        sel.innerHTML = '<option value="">Erro ao carregar alunos</option>';
    }
}

function docIcon(ok) {
    return ok ? '<span class="doc-ok">✓</span>' : '<span class="doc-pendente">—</span>';
}

async function loadDocumentos() {
    const q = (document.getElementById('searchInput')?.value || '').trim();
    const tbody = document.getElementById('docsTable');
    if (!tbody) return;
    if (q.length < MIN_CHARS_BUSCA) {
        tbody.innerHTML = '<tr><td colspan="11" class="text-center text-muted">Digite pelo menos 3 caracteres para buscar.</td></tr>';
        return;
    }
    try {
        const res = await fetch(`/api/documentos?q=${encodeURIComponent(q)}`);
        if (!res.ok) throw new Error('Erro ao carregar');
        const docs = await res.json();
        if (!Array.isArray(docs)) throw new Error('Resposta inválida');

        if (docs.length === 0) {
            tbody.innerHTML = '<tr><td colspan="11" class="text-center text-muted">Nenhum aluno encontrado.</td></tr>';
            return;
        }

        tbody.innerHTML = docs.map(d => {
            const docId = d.id !== null ? d.id : '';
            const nome = (d.aluno_nome || '').replace(/"/g, '&quot;');
            const curso = (d.aluno_curso || '').replace(/"/g, '&quot;');
            return `
        <tr>
            <td>${escapeHtml(d.aluno_nome || '-')}</td>
            <td>${escapeHtml(d.aluno_curso || '-')}</td>
            <td>${docIcon(d.certidao)}</td>
            <td>${docIcon(d.rg)}</td>
            <td>${docIcon(d.cpf)}</td>
            <td>${docIcon(d.endereco)}</td>
            <td>${docIcon(d.foto)}</td>
            <td>${docIcon(d.historico)}</td>
            <td>${docIcon(d.certificado)}</td>
            <td>${docIcon(d.diploma)}</td>
            <td>
                <button class="btn btn-sm btn-outline" data-aluno-id="${d.aluno_id}" data-doc-id="${docId}" data-aluno-nome="${nome}" data-aluno-curso="${curso}" onclick="editDoc(this)">Editar</button>
            </td>
        </tr>
    `}).join('');
    } catch {
        tbody.innerHTML = '<tr><td colspan="11" class="text-center text-muted">Erro ao carregar documentos. Tente novamente.</td></tr>';
    }
}

function openModalForEdit(alunoId, docId, docData, alunoNome, alunoCurso) {
    const sel = document.getElementById('studentSelect');
    const label = (alunoNome && alunoCurso) ? `${alunoNome} — ${alunoCurso}` : (alunoNome || `Aluno #${alunoId}`);
    sel.innerHTML = '<option value="">Selecione um aluno...</option>' +
        `<option value="${alunoId}">${escapeHtml(label)}</option>`;
    sel.value = String(alunoId);
    sel.disabled = true;
    document.querySelectorAll('#docForm input[name="docs"]').forEach(cb => {
        if (cb.value !== 'diploma') cb.checked = docData ? (docData[cb.value] || false) : false;
    });
    document.getElementById('docForm').dataset.editId = docId || '';
    showModal('docModal');
}

function closeModal() {
    hideModal('docModal');
}

async function editDoc(btn) {
    const alunoId = parseInt(btn.dataset.alunoId);
    const docId = btn.dataset.docId ? parseInt(btn.dataset.docId) : null;
    const alunoNome = btn.dataset.alunoNome || '';
    const alunoCurso = btn.dataset.alunoCurso || '';
    try {
        if (docId) {
            const res = await fetch(`/api/documentos/${docId}`);
            if (!res.ok) {
                const err = await res.json().catch(() => ({}));
                showToast(err.erro || 'Erro ao carregar documento.', 'error');
                return;
            }
            const doc = await res.json();
            openModalForEdit(doc.aluno_id, doc.id, doc, doc.aluno_nome, doc.aluno_curso);
        } else {
            openModalForEdit(alunoId, null, null, alunoNome, alunoCurso);
        }
    } catch (err) {
        showToast('Erro ao carregar documento. Tente novamente.', 'error');
    }
}

async function saveDoc(e) {
    e.preventDefault();
    const f = e.target;
    const alunoId = parseInt(f.studentSelect.value);
    if (!alunoId) {
        showToast('Selecione um aluno.', 'error');
        return;
    }

    const btn = f.querySelector('button[type="submit"]');
    if (btn) btn.disabled = true;
    try {
        const data = { aluno_id: alunoId };
        DOC_CAMPOS.forEach(k => {
            data[k] = f.querySelector(`[name="docs"][value="${k}"]`)?.checked || false;
        });

        const editId = f.dataset.editId;
        const url = editId ? `/api/documentos/${editId}` : '/api/documentos';
        const method = editId ? 'PUT' : 'POST';
        const res = await fetch(url, {
            method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });

        if (res.ok) {
            showToast('Documentos salvos!');
            closeModal();
            delete f.dataset.editId;
            loadDocumentos();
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
