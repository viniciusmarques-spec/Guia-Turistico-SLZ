from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (
    StringField,
    TextAreaField,
    PasswordField,
    SelectField,
    IntegerField,
    FloatField,
    DecimalField,
    BooleanField,
    DateField,
    DateTimeLocalField,
    SubmitField,
)
from wtforms.validators import DataRequired, Email, Length, EqualTo, Optional, NumberRange


class LoginForm(FlaskForm):
    email = StringField("E-mail", validators=[DataRequired(), Email()])
    password = PasswordField("Senha", validators=[DataRequired()])
    remember = BooleanField("Manter conectado")
    submit = SubmitField("Entrar")


class RegisterForm(FlaskForm):
    name = StringField("Nome completo", validators=[DataRequired(), Length(min=2, max=120)])
    email = StringField("E-mail", validators=[DataRequired(), Email(), Length(max=150)])
    password = PasswordField("Senha", validators=[DataRequired(), Length(min=6, max=100)])
    confirm_password = PasswordField(
        "Confirmar senha", validators=[DataRequired(), EqualTo("password", message="As senhas devem coincidir.")]
    )
    submit = SubmitField("Criar conta")


class ProfileForm(FlaskForm):
    name = StringField("Nome completo", validators=[DataRequired(), Length(min=2, max=120)])
    city = StringField("Cidade de origem", validators=[Optional(), Length(max=100)])
    bio = TextAreaField("Sobre você", validators=[Optional(), Length(max=500)])
    submit = SubmitField("Salvar perfil")


class ChangePasswordForm(FlaskForm):
    current_password = PasswordField("Senha atual", validators=[DataRequired()])
    new_password = PasswordField("Nova senha", validators=[DataRequired(), Length(min=6, max=100)])
    confirm_password = PasswordField(
        "Confirmar nova senha",
        validators=[DataRequired(), EqualTo("new_password", message="As senhas devem coincidir.")],
    )
    submit = SubmitField("Atualizar senha")


class CategoryForm(FlaskForm):
    name = StringField("Nome da categoria", validators=[DataRequired(), Length(min=2, max=100)])
    description = TextAreaField("Descrição", validators=[Optional(), Length(max=500)])
    icon = StringField("Ícone Bootstrap (ex: bi-umbrella)", validators=[Optional(), Length(max=60)])
    submit = SubmitField("Salvar categoria")


class PlaceForm(FlaskForm):
    name = StringField("Nome do ponto turístico", validators=[DataRequired(), Length(min=2, max=150)])
    category_id = SelectField("Categoria", coerce=int, validators=[DataRequired()])
    description = TextAreaField("Descrição", validators=[DataRequired(), Length(min=10)])
    address = StringField("Endereço", validators=[DataRequired(), Length(max=255)])
    neighborhood = StringField("Bairro", validators=[Optional(), Length(max=100)])
    region = SelectField(
        "Região",
        choices=[
            ("Centro Histórico", "Centro Histórico"),
            ("Litoral e Praias", "Litoral e Praias"),
            ("Zona Moderna e Gastronômica", "Zona Moderna e Gastronômica"),
            ("Arredores e Cultura Popular", "Arredores e Cultura Popular"),
        ],
    )
    opening_hours = StringField("Horário de funcionamento", validators=[Optional(), Length(max=150)])
    entry_fee = StringField("Entrada / Ingresso", validators=[Optional(), Length(max=100)])
    phone = StringField("Telefone / Contato", validators=[Optional(), Length(max=50)])
    website = StringField("Site oficial", validators=[Optional(), Length(max=255)])
    instagram = StringField("Instagram (ex: @guiaslz)", validators=[Optional(), Length(max=100)])
    accessibility = StringField("Acessibilidade", validators=[Optional(), Length(max=200)])
    latitude = FloatField("Latitude", validators=[Optional()])
    longitude = FloatField("Longitude", validators=[Optional()])
    is_featured = BooleanField("Destacar na página inicial")
    image = FileField(
        "Imagem do local",
        validators=[FileAllowed(["jpg", "jpeg", "png", "webp", "gif"], "Apenas imagens são permitidas.")],
    )
    submit = SubmitField("Salvar local")


class ReviewForm(FlaskForm):
    rating = SelectField(
        "Nota",
        coerce=int,
        choices=[(5, "5 - Excelente"), (4, "4 - Muito bom"), (3, "3 - Bom"), (2, "2 - Regular"), (1, "1 - Ruim")],
        validators=[DataRequired(), NumberRange(min=1, max=5)],
    )
    comment = TextAreaField("Comentário", validators=[DataRequired(), Length(min=5, max=1000)])
    submit = SubmitField("Publicar avaliação")


class ItineraryForm(FlaskForm):
    title = StringField("Título do roteiro", validators=[DataRequired(), Length(min=3, max=150)])
    description = TextAreaField("Descrição / Observações", validators=[Optional(), Length(max=1000)])
    start_date = DateField("Data prevista", validators=[Optional()])
    is_public = BooleanField("Roteiro público (pode ser compartilhado)", default=True)
    submit = SubmitField("Salvar roteiro")


class EventForm(FlaskForm):
    title = StringField("Título do evento", validators=[DataRequired(), Length(min=3, max=150)])
    category_id = SelectField("Categoria", coerce=int, validators=[Optional()])
    description = TextAreaField("Descrição", validators=[DataRequired(), Length(min=10)])
    location = StringField("Local", validators=[DataRequired(), Length(max=255)])
    neighborhood = StringField("Bairro", validators=[Optional(), Length(max=100)])
    start_date = DateTimeLocalField("Início", format="%Y-%m-%dT%H:%M", validators=[DataRequired()])
    end_date = DateTimeLocalField("Término", format="%Y-%m-%dT%H:%M", validators=[Optional()])
    is_free = BooleanField("Entrada gratuita", default=True)
    price = DecimalField("Preço (R$)", places=2, validators=[Optional(), NumberRange(min=0)])
    image = FileField(
        "Imagem do evento",
        validators=[FileAllowed(["jpg", "jpeg", "png", "webp", "gif"], "Apenas imagens são permitidas.")],
    )
    submit = SubmitField("Salvar evento")


class PartnerApplyForm(FlaskForm):
    business_name = StringField("Nome do estabelecimento / marca", validators=[DataRequired(), Length(min=2, max=150)])
    business_type = SelectField(
        "Tipo de parceiro",
        choices=[
            ("agencia", "Agência de Turismo"),
            ("guia", "Guia Turístico"),
            ("restaurante", "Restaurante"),
            ("hotel", "Hotel / Pousada"),
            ("transporte", "Transporte Turístico"),
            ("passeios", "Organizador de Passeios"),
        ],
        validators=[DataRequired()],
    )
    document_number = StringField("CNPJ ou CPF", validators=[DataRequired(), Length(min=8, max=30)])
    phone = StringField("Telefone / WhatsApp", validators=[DataRequired(), Length(max=50)])
    email = StringField("E-mail comercial", validators=[DataRequired(), Email()])
    website = StringField("Site ou Instagram", validators=[Optional(), Length(max=255)])
    description = TextAreaField("Descrição dos serviços oferecidos", validators=[DataRequired(), Length(min=15, max=1200)])
    submit = SubmitField("Enviar solicitação")


class ServiceForm(FlaskForm):
    title = StringField("Título do serviço / passeio", validators=[DataRequired(), Length(min=3, max=150)])
    service_type = SelectField(
        "Tipo",
        choices=[
            ("Passeio", "Passeio Guiado"),
            ("City Tour", "City Tour"),
            ("Experiência Cultural", "Experiência Cultural"),
            ("Gastronomia", "Experiência Gastronômica"),
            ("Traslado", "Traslado / Transporte"),
            ("Hospedagem", "Hospedagem"),
        ],
    )
    description = TextAreaField("Descrição completa", validators=[DataRequired(), Length(min=15)])
    price = DecimalField("Preço por pessoa (R$)", places=2, validators=[DataRequired(), NumberRange(min=0)])
    max_participants = IntegerField("Vagas por saída", default=12, validators=[DataRequired(), NumberRange(min=1, max=200)])
    available_days = StringField("Disponibilidade (ex: Seg a Sáb, 08h e 14h)", validators=[DataRequired(), Length(max=120)])
    duration = StringField("Duração (ex: 4 horas)", validators=[DataRequired(), Length(max=80)])
    meeting_point = StringField("Ponto de encontro", validators=[Optional(), Length(max=200)])
    status = SelectField("Status", choices=[("active", "Ativo"), ("paused", "Pausado")])
    image = FileField(
        "Imagem do serviço",
        validators=[FileAllowed(["jpg", "jpeg", "png", "webp", "gif"], "Apenas imagens são permitidas.")],
    )
    submit = SubmitField("Salvar serviço")


class ReservationForm(FlaskForm):
    reservation_date = DateField("Data desejada", validators=[DataRequired()])
    participants = IntegerField("Quantidade de participantes", default=1, validators=[DataRequired(), NumberRange(min=1, max=50)])
    notes = StringField("Observações (opcional)", validators=[Optional(), Length(max=255)])
    submit = SubmitField("Solicitar reserva")
