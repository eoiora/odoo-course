from odoo import fields, models


class HrHospitalPatient(models.Model):
    _name = 'hr.hospital.patient'
    _description = 'Пацієнт'
    _order = 'name'

    name = fields.Char(string="Ім'я", required=True)
    birth_date = fields.Date(string='Дата народження')
    gender = fields.Selection(
        selection=[
            ('male', 'Чоловіча'),
            ('female', 'Жіноча'),
        ],
        string='Стать',
    )
    phone = fields.Char(string='Телефон')
    doctor_id = fields.Many2one(
        comodel_name='hr.hospital.doctor',
        string='Персональний лікар',
    )
    active = fields.Boolean(default=True)
