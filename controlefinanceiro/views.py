from datetime import timedelta


from django.shortcuts import get_object_or_404, render, redirect
from django.utils.timezone import localdate
from django.utils import timezone

from controlefinanceiro.models import Categoria, Movimentacao, Orcamento, Recorrentes
from .forms import CategoriaForm, ReceitaForm, CadastroUsuarioForm, LoginForm, DespesaForm, OrcamentoForm, RecorrentesForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages as django_messages
from django.db.models import Q, Sum
from django.contrib import messages







def cadastro_usuario(request):

    if request.method == 'POST':

        form = CadastroUsuarioForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Conta criada com sucesso!'
            )

            return redirect('login')

    else:
        form = CadastroUsuarioForm()

    return render(
        request,
        'registration/cadastro.html',
        {'form': form}
    )

def login_usuario(request):

    if request.method == 'POST':

        form = LoginForm(request.POST)

        if form.is_valid():

            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            usuario = authenticate(
                request,
                username=username,
                password=password
            )

            if usuario is not None:

                login(request, usuario)

                return redirect('receitas')

            else:
                messages.error(
                    request,
                    'Usuário ou senha incorretos!'
                )

    else:
        form = LoginForm()

    return render(
        request,
        'registration/login.html',
        {'form': form}
    )
def logout_usuario(request):

    logout(request)

    return redirect('login')
# Create your views here.
def home(request):
    return render(request, 'index.html')

def cadastrar_categoria(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            categoria = form.save(commit=False)
            categoria.usuario = request.user
            categoria.save()
            return redirect('cadastrar_categoria')
    else:
        form = CategoriaForm()
    return render(request, 'cadastrar_categoria.html', {'form': form})

@login_required
def cadastrar_receita(request):

    if request.method == 'POST':

        form = ReceitaForm(
            request.POST,
            usuario=request.user
        )

        if form.is_valid():

            receita = form.save(commit=False)

            receita.usuario = request.user
            receita.tipo = 'R'

            receita.save()

            return redirect('cadastrar_receita')

    else:

        form = ReceitaForm(usuario=request.user)

    return render(
        request,
        'cadastrar_receitas.html',
        {'form': form}
    )
@login_required
def receitas(request):

    receitas = Movimentacao.objects.filter(
        usuario=request.user,
        tipo='R'
    )

    busca = request.GET.get('q', '')
    filtro = request.GET.get('filtro', '')

    hoje = localdate()

    # Busca pela descrição
    if busca:
        receitas = receitas.filter(
            Q(descricao__icontains=busca) |
            Q(observacao__icontains=busca)
        )

    # Filtros por período
    if filtro == 'hoje':
        receitas = receitas.filter(data=hoje)

    elif filtro == 'ontem':
        ontem = hoje - timedelta(days=1)
        receitas = receitas.filter(data=ontem)

    elif filtro == 'estasemana':
        inicio_semana = hoje - timedelta(days=hoje.weekday())
        receitas = receitas.filter(data__range=[inicio_semana, hoje])

    elif filtro == 'estemes':
        receitas = receitas.filter(
            data__year=hoje.year,
            data__month=hoje.month
        )

    elif filtro == 'mespassado':
        primeiro_dia_mes = hoje.replace(day=1)
        ultimo_dia_mes_anterior = primeiro_dia_mes - timedelta(days=1)

        receitas = receitas.filter(
            data__year=ultimo_dia_mes_anterior.year,
            data__month=ultimo_dia_mes_anterior.month
        )

    elif filtro == 'esteano':
        receitas = receitas.filter(data__year=hoje.year)

    elif filtro == 'anopassado':
        receitas = receitas.filter(data__year=hoje.year - 1)

    return render(
        request,
        'receitas.html',
        {
            'receitas': receitas,
            'busca': busca,
            'filtro': filtro,
        }
    )

@login_required
def despesas(request):

    despesas = Movimentacao.objects.filter(
        usuario=request.user,
        tipo='D'
    )

    return render(
        request,
        'despesas.html',
        {'despesas': despesas}
    )

@login_required
def editar_receita(request, receita_id):
    receita = get_object_or_404(Movimentacao, id=receita_id)
    if request.method == "POST":
        form = ReceitaForm(request.POST, instance=receita)
        if form.is_valid():
            form.save()
            messages.success(request, "Item atualizado com sucesso!")
            return redirect('receitas')
    else:
        form = ReceitaForm(instance=receita)
    return render(request, 'editar_receita.html', {'form': form, 'receita': receita})


@login_required
def excluir_receita(request, receita_id):

    receita = get_object_or_404(
        Movimentacao,
        id=receita_id,
        usuario=request.user,
        tipo='R'
    )

    if request.method == 'POST':

        receita.delete()

        messages.success(
            request,
            'Receita excluída com sucesso!'
        )

        return redirect('receitas')

    return render(
        request,
        'excluir_receita.html',
        {'receita': receita}
    )


@login_required
def cadastrar_despesa(request):

    if request.method == 'POST':

        form = DespesaForm(
            request.POST,
            usuario=request.user
        )

        if form.is_valid():

            despesa = form.save(commit=False)

            despesa.usuario = request.user
            despesa.tipo = 'D'

            despesa.save()

            return redirect('cadastrar_despesa')

    else:

        form = DespesaForm(usuario=request.user)

    return render(
        request,
        'cadastrar_despesa.html',
        {'form': form}
    )


@login_required
def editar_despesa(request, despesa_id):
    despesa = get_object_or_404(Movimentacao, id=despesa_id)
    if request.method == "POST":
        form = DespesaForm(request.POST, instance=despesa)
        if form.is_valid():
            form.save()
            messages.success(request, "Item atualizado com sucesso!")
            return redirect('despesas')
    else:
        form = DespesaForm(instance=despesa)
    return render(request, 'editar_despesa.html', {'form': form, 'despesa': despesa})


@login_required
def excluir_despesa(request, despesa_id):

    despesa = get_object_or_404(
        Movimentacao,
        id=despesa_id,
        usuario=request.user,
        tipo='D'
    )

    if request.method == 'POST':

        despesa.delete()

        messages.success(
            request,
            'Receita excluída com sucesso!'
        )

        return redirect('receitas')

    return render(
        request,
        'excluir_despesa.html',
        {'despesa': despesa}
    )


@login_required
def editar_categoria(request, categoria_id):
    categoria = get_object_or_404(Categoria, id=categoria_id)
    if request.method == "POST":
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, "Item atualizado com sucesso!")
            return redirect('categorias')
    else:
        form = CategoriaForm(instance=categoria)
    return render(request, 'editar_categoria.html', {'form': form, 'categoria': categoria})


@login_required
def excluir_categoria(request, categoria_id):

    categoria = get_object_or_404(
        Categoria,
        id=categoria_id,
        usuario=request.user
    )

    if request.method == 'POST':

        categoria.delete()

        messages.success(
            request,
            'Categoria excluída com sucesso!'
        )

        return redirect('categorias')

    return render(
        request,
        'excluir_categoria.html',
        {'categoria': categoria}
    )

@login_required
def categorias(request):
    categorias = Categoria.objects.filter(
        usuario=request.user
    )

    return render(
        request,
        'categorias.html',
        {'categorias': categorias}
    )


# =================================
# ORÇAMENTOS
# =================================



@login_required
def orcamentos(request):

    hoje = timezone.localdate()

    mes = int(request.GET.get('mes', hoje.month))
    ano = int(request.GET.get('ano', hoje.year))

    orcamentos = Orcamento.objects.filter(
        usuario=request.user,
        mes=mes,
        ano=ano
    ).select_related('categoria')

    for orcamento in orcamentos:

        gasto = Movimentacao.objects.filter(
            usuario=request.user,
            categoria=orcamento.categoria,
            tipo='D',
            data__month=orcamento.mes,
            data__year=orcamento.ano
        ).aggregate(
            total=Sum('valor')
        )['total'] or 0

        orcamento.gasto = gasto

        percentual = (
            (gasto / orcamento.limite) * 100
            if orcamento.limite else 0
        )

        orcamento.percentual = percentual

        orcamento.percentual_barra = min(
            float(percentual), 100
        )

        orcamento.restante = orcamento.limite - gasto

    meses = [
        (1, 'Janeiro'),
        (2, 'Fevereiro'),
        (3, 'Março'),
        (4, 'Abril'),
        (5, 'Maio'),
        (6, 'Junho'),
        (7, 'Julho'),
        (8, 'Agosto'),
        (9, 'Setembro'),
        (10, 'Outubro'),
        (11, 'Novembro'),
        (12, 'Dezembro'),
    ]

    anos = range(2024, hoje.year + 3)

    return render(request, 'orcamentos.html', {
        'orcamentos': orcamentos,
        'mes': mes,
        'ano': ano,
        'meses': meses,
        'anos': anos,
    })


@login_required
def cadastrar_orcamento(request):

    if request.method == 'POST':
        form = OrcamentoForm(
            request.POST,
            usuario=request.user
        )

        if form.is_valid():
            orcamento = form.save(commit=False)
            orcamento.usuario = request.user
            orcamento.save()

            django_messages.success(
                request,
                'Orçamento cadastrado com sucesso!'
            )

            return redirect('orcamentos')

    else:
        form = OrcamentoForm(usuario=request.user)

    return render(
        request,
        'cadastrar_orcamento.html',
        {'form': form}
    )


@login_required
def editar_orcamento(request, orcamento_id):

    orcamento = get_object_or_404(
        Orcamento,
        id=orcamento_id,
        usuario=request.user
    )

    if request.method == 'POST':
        form = OrcamentoForm(
            request.POST,
            instance=orcamento,
            usuario=request.user
        )

        if form.is_valid():
            form.save()

            django_messages.success(
                request,
                'Orçamento atualizado com sucesso!'
            )

            return redirect('orcamentos')

    else:
        form = OrcamentoForm(
            instance=orcamento,
            usuario=request.user
        )

    return render(
        request,
        'editar_orcamento.html',
        {
            'form': form,
            'orcamento': orcamento
        }
    )


@login_required
def excluir_orcamento(request, orcamento_id):

    orcamento = get_object_or_404(
        Orcamento,
        id=orcamento_id,
        usuario=request.user
    )

    if request.method == 'POST':
        orcamento.delete()

        django_messages.success(
            request,
            'Orçamento excluído com sucesso!'
        )

        return redirect('orcamentos')

    return render(
        request,
        'excluir_orcamento.html',
        {'orcamento': orcamento}
    )





# =================================
# MOVIMENTAÇÕES RECORRENTES
# =================================

@login_required
def recorrentes(request):

    recorrentes = Recorrentes.objects.filter(
        usuario=request.user
    ).select_related('categoria')

    return render(
        request,
        'recorrentes.html',
        {'recorrentes': recorrentes}
    )





@login_required
def cadastrar_recorrente(request):

    if request.method == 'POST':

        form = RecorrentesForm(
            request.POST,
            usuario=request.user
        )

        if form.is_valid():

            recorrente = form.save(commit=False)

            recorrente.usuario = request.user

            recorrente.proxima_data = (
                recorrente.calcular_proxima_data()
            )

            recorrente.save()

            django_messages.success(
                request,
                'Despesa recorrente cadastrada com sucesso!'
            )

            return redirect('recorrentes')

    else:
        form = RecorrentesForm(usuario=request.user)

    return render(
        request,
        'cadastrar_recorrente.html',
        {'form': form}
    )



@login_required
def editar_recorrente(request, recorrente_id):

    recorrente = get_object_or_404(
        Recorrentes,
        id=recorrente_id,
        usuario=request.user
    )

    if request.method == 'POST':
        form = RecorrentesForm(
            request.POST,
            instance=recorrente,
            usuario=request.user
        )

        if form.is_valid():
            form.save()

            django_messages.success(
                request,
                'Movimentação recorrente atualizada com sucesso!'
            )

            return redirect('recorrentes')

    else:
        form = RecorrentesForm(
            instance=recorrente,
            usuario=request.user
        )

    return render(
        request,
        'editar_recorrente.html',
        {
            'form': form,
            'recorrente': recorrente
        }
    )


@login_required
def excluir_recorrente(request, recorrente_id):

    recorrente = get_object_or_404(
        Recorrentes,
        id=recorrente_id,
        usuario=request.user
    )

    if request.method == 'POST':
        recorrente.delete()

        django_messages.success(
            request,
            'Movimentação recorrente excluída com sucesso!'
        )

        return redirect('recorrentes')

    return render(
        request,
        'excluir_recorrente.html',
        {'recorrente': recorrente}
    )
