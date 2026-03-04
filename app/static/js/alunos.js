/**
 * Cadastro de Alunos
 */

let alunoEditId = null;

const MIN_CHARS_BUSCA = 3;

document.addEventListener('DOMContentLoaded', () => {
    loadAlunos();
    document.getElementById('searchInput')?.addEventListener('input', debounce(loadAlunos, 300));
    document.getElementById('newStudentBtn')?.addEventListener('click', () => openModal());
    document.getElementById('closeModalBtn')?.addEventListener('click', () => closeModal());
    document.getElementById('cancelBtn')?.addEventListener('click', () => closeModal());
    document.getElementById('studentForm')?.addEventListener('submit', saveAluno);
    document.getElementById('cpf')?.addEventListener('input', aplicarMascaraCPF);
    document.getElementById('cpf')?.addEventListener('blur', buscarAlunoPorCPF);
});

async function loadAlunos() {
    const q = (document.getElementById('searchInput')?.value || '').trim();
    const tbody = document.getElementById('studentsTable');
    if (!tbody) return;
    if (q.length < MIN_CHARS_BUSCA) {
        tbody.innerHTML = '<tr><td colspan="6" class="text-center text-muted">Digite pelo menos 3 caracteres para buscar.</td></tr>';
        return;
    }
    try {
        const res = await fetch(`/api/alunos?q=${encodeURIComponent(q)}`);
        if (!res.ok) throw new Error('Erro ao carregar');
        const alunos = await res.json();
        if (!Array.isArray(alunos)) throw new Error('Resposta inválida');

        if (alunos.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center text-muted">Nenhum aluno encontrado.</td></tr>';
            return;
        }

        tbody.innerHTML = alunos.map(a => `
        <tr>
            <td>${escapeHtml(a.nome)}</td>
            <td>${formatCPF(a.cpf)}</td>
            <td>${escapeHtml(a.curso)}</td>
            <td>${escapeHtml(a.turma)}</td>
            <td><span class="badge badge-${getBadgeClass(a.status)}">${getStatusText(a.status)}</span></td>
            <td>
                <button class="btn btn-sm btn-outline" onclick="editAluno(${a.id})">Editar</button>
                <button class="btn btn-sm btn-danger" data-id="${a.id}" data-nome="${escapeHtml(a.nome)}" onclick="deleteAluno(this.dataset.id, this.dataset.nome)">Excluir</button>
            </td>
        </tr>
    `).join('');
    } catch (err) {
        tbody.innerHTML = '<tr><td colspan="6" class="text-center text-muted">Erro ao carregar alunos. Tente novamente.</td></tr>';
    }
}

async function buscarAlunoPorCPF() {
    if (alunoEditId) return;
    const cpfInput = document.getElementById('cpf');
    if (!cpfInput) return;
    const cpfRaw = (cpfInput.value || '').replace(/\D/g, '');
    if (cpfRaw.length !== 11 || !validarCPF(cpfRaw)) return;
    try {
        const res = await fetch(`/api/alunos/por-cpf?cpf=${encodeURIComponent(cpfRaw)}`);
        if (!res.ok) return;
        const aluno = await res.json();
        if (!aluno) return;
        preencherDadosPessoais(aluno);
        showToast('Dados preenchidos com base em cadastro existente.');
    } catch {
        /* ignora erro de rede */
    }
}

function preencherDadosPessoais(aluno) {
    document.getElementById('nome').value = aluno.nome || '';
    document.getElementById('dataNascimento').value = aluno.data_nascimento || '';
    document.getElementById('rg').value = aluno.rg || '';
    document.getElementById('rgExpedidor').value = aluno.rg_expedidor || '';
    document.getElementById('rgDataExpedicao').value = aluno.rg_data_expedicao || '';
    document.getElementById('nacionalidade').value = aluno.nacionalidade || '';
    document.getElementById('naturalidade').value = aluno.naturalidade || '';
    document.getElementById('uf').value = aluno.uf || '';
    document.getElementById('nomeMae').value = aluno.nome_mae || '';
    document.getElementById('nomePai').value = aluno.nome_pai || '';
    document.getElementById('endereco').value = aluno.endereco || '';
    document.getElementById('telefone').value = aluno.telefone || '';
    document.getElementById('email').value = aluno.email || '';
}

function aplicarMascaraCPF(e) {
    const input = e.target;
    let v = input.value.replace(/\D/g, '');
    if (v.length > 11) v = v.slice(0, 11);
    if (v.length <= 3) {
        input.value = v;
    } else if (v.length <= 6) {
        input.value = v.replace(/(\d{3})(\d+)/, '$1.$2');
    } else if (v.length <= 9) {
        input.value = v.replace(/(\d{3})(\d{3})(\d+)/, '$1.$2.$3');
    } else {
        input.value = v.replace(/(\d{3})(\d{3})(\d{3})(\d+)/, '$1.$2.$3-$4');
    }
}

function getBadgeClass(status) {
    switch (status) {
        case 'ativo': return 'badge-success';
        case 'concluido': return 'badge-info';
        case 'evadido': return 'badge-warning';
        default: return 'badge-info';
    }
}

function getStatusText(status) {
    switch (status) {
        case 'ativo': return 'Ativo';
        case 'concluido': return 'Concluído';
        case 'evadido': return 'Evadido';
        default: return status || 'Desconhecido';
    }
}

function openModal(aluno = null) {
    alunoEditId = aluno?.id || null;
    document.getElementById('modalTitle').textContent = aluno ? 'Editar Aluno' : 'Novo Aluno';
    const f = document.getElementById('studentForm');
    f.reset();
    if (aluno) {
        document.getElementById('nome').value = aluno.nome;
        document.getElementById('dataNascimento').value = aluno.data_nascimento;
        document.getElementById('rg').value = aluno.rg;
        document.getElementById('rgExpedidor').value = aluno.rg_expedidor || '';
        document.getElementById('rgDataExpedicao').value = aluno.rg_data_expedicao || '';
        document.getElementById('cpf').value = aluno.cpf ? formatCPF(String(aluno.cpf)) : '';
        document.getElementById('nacionalidade').value = aluno.nacionalidade || '';
        document.getElementById('naturalidade').value = aluno.naturalidade || '';
        document.getElementById('uf').value = aluno.uf || '';
        document.getElementById('nomeMae').value = aluno.nome_mae;
        document.getElementById('nomePai').value = aluno.nome_pai || '';
        document.getElementById('endereco').value = aluno.endereco;
        document.getElementById('telefone').value = aluno.telefone;
        document.getElementById('email').value = aluno.email || '';
        document.getElementById('curso').value = aluno.curso;
        document.getElementById('turma').value = aluno.turma;
        document.getElementById('turno').value = aluno.turno;
        document.getElementById('anoIngresso').value = aluno.ano_ingresso;
        document.getElementById('anoFormatura').value = aluno.ano_formatura || '';
        document.getElementById('status').value = aluno.status;
    }
    showModal('studentModal');
}

function closeModal() {
    alunoEditId = null;
    hideModal('studentModal');
}

async function editAluno(id) {
    try {
        const res = await fetch(`/api/alunos/${id}`);
        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            showToast(err.erro || 'Erro ao carregar aluno.', 'error');
            return;
        }
        const aluno = await res.json();
        openModal(aluno);
    } catch (err) {
        showToast('Erro ao carregar aluno. Tente novamente.', 'error');
    }
}

async function deleteAluno(id, nome = '') {
    if (!confirm(nome ? `Excluir o aluno "${nome}"?\n\nDocumentos e registros de diploma vinculados também serão excluídos. Essa ação não pode ser desfeita.` : 'Excluir este aluno? Documentos e registros vinculados também serão excluídos.')) return;
    const res = await fetch(`/api/alunos/${id}`, { method: 'DELETE' });
    if (res.ok) {
        showToast('Aluno excluído com sucesso.');
        loadAlunos();
    } else {
        showToast('Erro ao excluir.', 'error');
    }
}

async function saveAluno(e) {
    e.preventDefault();
    const f = e.target;
    const cpfInput = f.cpf || f.querySelector('#cpf');
    const cpfRaw = (cpfInput?.value || '').replace(/\D/g, '');
    if (!validarCPF(cpfRaw)) {
        showToast('CPF inválido. Verifique os dígitos.', 'error');
        return;
    }
    if (!validarData(f.dataNascimento.value, { obrigatorio: true, naoFutura: true })) {
        showToast('Data de nascimento inválida ou futura.', 'error');
        return;
    }
    if (f.rgDataExpedicao?.value && !validarData(f.rgDataExpedicao.value, { naoFutura: true })) {
        showToast('Data de expedição do RG inválida ou futura.', 'error');
        return;
    }
    const btn = f.querySelector('button[type="submit"]');
    if (btn) btn.disabled = true;
    try {
        const data = {
            nome: f.nome.value.trim(),
            data_nascimento: f.dataNascimento.value,
            rg: f.rg.value.trim(),
            rg_expedidor: f.rgExpedidor?.value.trim() || null,
            rg_data_expedicao: f.rgDataExpedicao?.value || null,
            cpf: cpfRaw,
            nacionalidade: f.nacionalidade?.value.trim() || null,
            naturalidade: f.naturalidade?.value.trim() || null,
            uf: f.uf?.value.trim() || null,
            nome_mae: f.nomeMae.value.trim(),
            nome_pai: f.nomePai.value.trim() || null,
            endereco: f.endereco.value.trim(),
            telefone: f.telefone.value.trim(),
            email: f.email.value.trim() || null,
            curso: f.curso.value.trim(),
            turma: f.turma.value.trim(),
            turno: f.turno.value,
            ano_ingresso: parseInt(f.anoIngresso.value),
            ano_formatura: f.anoFormatura.value ? parseInt(f.anoFormatura.value) : null,
            status: f.status.value
        };

        const url = alunoEditId ? `/api/alunos/${alunoEditId}` : '/api/alunos';
        const method = alunoEditId ? 'PUT' : 'POST';
        const res = await fetch(url, {
            method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });

        if (res.ok) {
            showToast(alunoEditId ? 'Aluno atualizado!' : 'Aluno cadastrado com sucesso!');
            closeModal();
            loadAlunos();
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
