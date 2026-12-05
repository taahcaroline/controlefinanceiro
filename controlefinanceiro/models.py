
from datetime import timedelta
import calendar

from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.core.exceptions import ValidationError

# =================================
# CATEGORIAS
# =================================

class Categoria(models.Model):

    TIPOS = [
        ('R', 'Receita'),
        ('D', 'Despesa'),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='categorias'
    )

    nome = models.CharField(max_length=50)

    tipo = models.CharField(
        max_length=1,
        choices=TIPOS
    )

    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nome']
        constraints = [
            models.UniqueConstraint(
                fields=['usuario', 'nome', 'tipo'],
                name='categoria_unica_usuario'
            )
        ]

    def __str__(self):
        return self.nome


# =================================
# MOVIMENTAÇÕES
# =================================

class Movimentacao(models.Model):

    TIPOS = [
        ('R', 'Receita'),
        ('D', 'Despesa'),
    ]

    FORMAS_PAGAMENTO = [
        ('DINHEIRO', 'Dinheiro'),
        ('PIX', 'Pix'),
        ('DEBITO', 'Débito'),
        ('CREDITO', 'Crédito'),
        ('BOLETO', 'Boleto'),
        ('OUTRO', 'Outro'),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='movimentacoes'
    )

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='movimentacoes'
    )

    descricao = models.CharField(max_length=150)

    tipo = models.CharField(
        max_length=1,
        choices=TIPOS
    )

    valor = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )

    data = models.DateField(default=timezone.localdate)

    forma_pagamento = models.CharField(
        max_length=20,
        choices=FORMAS_PAGAMENTO,
        blank=True
    )

    observacao = models.TextField(blank=True)

    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-data', '-criada_em']

    def __str__(self):
        return f'{self.descricao} - R$ {self.valor}'


# =================================
# ORÇAMENTO MENSAL
# =================================


class Orcamento(models.Model):

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orcamentos'
    )

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='orcamentos'
    )

    mes = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(12)
        ]
    )

    ano = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(2020),
            MaxValueValidator(2100)
        ]
    )

    limite = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )

    class Meta:
        ordering = ['-ano', '-mes', 'categoria__nome']

        constraints = [
            models.UniqueConstraint(
                fields=['usuario', 'categoria', 'mes', 'ano'],
                name='orcamento_unico_categoria_periodo'
            )
        ]

    def clean(self):
        super().clean()

        if self.categoria_id and self.usuario_id:
            if self.categoria.usuario_id != self.usuario_id:
                raise ValidationError(
                    'A categoria não pertence a este usuário.'
                )

            if self.categoria.tipo != 'D':
                raise ValidationError(
                    'O orçamento só pode ser associado a uma categoria de despesa.'
                )

    def __str__(self):
        return f'{self.categoria.nome} - {self.mes}/{self.ano}'


# =================================
# MOVIMENTAÇÕES RECORRENTES
# =================================



class Recorrentes(models.Model):

    FREQUENCIAS = [
        ('S', 'Semanal'),
        ('M', 'Mensal'),
        ('A', 'Anual'),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='recorrencias'
    )

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='recorrencias'
    )

    descricao = models.CharField(max_length=150)

    tipo = models.CharField(
        max_length=1,
        choices=Movimentacao.TIPOS
    )

    valor = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )

    frequencia = models.CharField(
        max_length=1,
        choices=FREQUENCIAS
    )

    data_inicio = models.DateField()

    proxima_data = models.DateField()

    data_fim = models.DateField(
        null=True,
        blank=True
    )

    ativa = models.BooleanField(default=True)

    class Meta:
        ordering = ['proxima_data', 'descricao']

    def calcular_proxima_data(self):

        data = self.data_inicio

        if self.frequencia == 'S':
            return data + timedelta(days=7)

        elif self.frequencia == 'M':

            mes = data.month + 1
            ano = data.year

            if mes > 12:
                mes = 1
                ano += 1

            dia = min(
                data.day,
                calendar.monthrange(ano, mes)[1]
            )

            return data.replace(
                year=ano,
                month=mes,
                day=dia
            )

        elif self.frequencia == 'A':

            ano = data.year + 1

            dia = min(
                data.day,
                calendar.monthrange(ano, data.month)[1]
            )

            return data.replace(
                year=ano,
                day=dia
            )

        return data

    def clean(self):
        super().clean()

        if self.categoria_id and self.usuario_id:

            if self.categoria.usuario_id != self.usuario_id:
                raise ValidationError(
                    'A categoria não pertence a este usuário.'
                )

            if self.categoria.tipo != self.tipo:
                raise ValidationError(
                    'O tipo da recorrência deve corresponder ao tipo da categoria.'
                )

        if self.data_inicio and self.proxima_data:

            if self.proxima_data < self.data_inicio:
                raise ValidationError(
                    'A próxima data não pode ser anterior à data de início.'
                )

        if self.data_fim and self.data_inicio:

            if self.data_fim < self.data_inicio:
                raise ValidationError(
                    'A data final não pode ser anterior à data de início.'
                )

    def __str__(self):
        return self.descricao



# =================================
# NOTIFICAÇÕES
# =================================

class Notificacoes(models.Model):

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notificacoes'
    )

    titulo = models.CharField(max_length=150)

    mensagem = models.TextField()

    lida = models.BooleanField(default=False)

    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criada_em']

    def __str__(self):
        return self.titulo


# =================================
# ANEXOS (OPCIONAL)
# =================================

class Attachment(models.Model):

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='anexos'
    )

    movimentacao = models.ForeignKey(
        Movimentacao,
        on_delete=models.CASCADE,
        related_name='anexos'
    )

    arquivo = models.FileField(
        upload_to='comprovantes/%Y/%m/'
    )

    descricao = models.CharField(
        max_length=150,
        blank=True
    )

    enviado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.descricao or self.arquivo.name
