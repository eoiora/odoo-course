from odoo import fields, models


class HospitalDoctorCategory(models.Model):
    _name = 'hospital.doctor.category'
    _description = 'Кваліфікація лікаря'
    _order = 'sequence, name'

    name = fields.Char(string='Назва', required=True)
    sequence = fields.Integer(string='Послідовність', default=10)
    is_intern = fields.Boolean(
        string='Категорія інтернів',
        help='Лікарі з цією кваліфікацією вважаються інтернами.',
    )
    doctor_ids = fields.One2many(
        comodel_name='hr.hospital.doctor',
        inverse_name='category_id',
        string='Лікарі',
    )

    _name_uniq = models.Constraint(
        'unique (name)',
        'Назва кваліфікації вже існує!',
    )
