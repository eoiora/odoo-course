from odoo import api,fields, models

class LibraryBook(models.Model):
    _name = 'library.book'
    _description = 'Книга'
    _order = 'name'

    name = fields.Char(string='Назва', required=True)
    author = fields.Char(string='Автор')
    isbn = fields.Char(string='ISBN')
    date_published = fields.Date(string='Дата видання')
    pages = fields.Integer(string='Кількість сторінок')
    description = fields.Text(string='Опис')
    state = fields.Selection(
        selection=[
            ('available', 'Доступна'),
            ('borrowed', 'Видана'),
            ('lost', 'Втрачена'),
        ],
        string='Статус',
        default='available',
        required=True,
    )
    active = fields.Boolean(string='Активна', default=True)

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        return records
