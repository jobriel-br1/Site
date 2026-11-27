from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Usuario, Sala, Reserva
from .constants import BLOCOS_HORARIO

OPCOES_INICIO = [
    (inicio.strftime('%H:%M'), inicio.strftime('%H:%M'))
    for inicio, _ in BLOCOS_HORARIO
]

OPCOES_FIM = [
    (fim.strftime('%H:%M'), fim.strftime('%H:%M'))
    for _, fim in BLOCOS_HORARIO
]


class CadastroUsuarioForm(UserCreationForm):
    nome_completo = forms.CharField(label="Nome", max_length=150)
    email = forms.EmailField(label="E-mail")
    nusp = forms.CharField(label="NUSP", max_length=20)
    funcao = forms.ChoiceField(label="Função", choices=Usuario.FUNCAO_CHOICES)

    class Meta:
        model = Usuario
        fields = ('email', 'nusp', 'funcao')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['nusp']  # Usa o NUSP ou Nome como login único
        user.first_name = self.cleaned_data['nome_completo']
        if commit:
            user.save()
        return user


class SalaForm(forms.ModelForm):
    class Meta:
        model = Sala
        fields = ['nome', 'departamento', 'capacidade']


class ReservaForm(forms.ModelForm):
    tipo_reserva = forms.ChoiceField(
        label="Tipo de reserva",
        choices=Reserva.TIPO_RESERVA_CHOICES,
        initial='PONTUAL',
    )
    data = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    hora_inicio = forms.ChoiceField(label="Horário de início", choices=OPCOES_INICIO)
    hora_fim = forms.ChoiceField(label="Horário de término", choices=OPCOES_FIM)

    class Meta:
        model = Reserva
        fields = ['sala', 'tipo_reserva', 'data', 'hora_inicio', 'hora_fim', 'atividade']

    def clean(self):
        cleaned_data = super().clean()
        inicio = cleaned_data.get('hora_inicio')
        fim = cleaned_data.get('hora_fim')
        if inicio and fim and fim <= inicio:
            self.add_error('hora_fim', "O horário de término deve ser maior que o de início.")
        return cleaned_data