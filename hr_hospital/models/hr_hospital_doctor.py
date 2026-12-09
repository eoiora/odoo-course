from odoo import fields, models


class HrHospitalDoctor(models.Model):
    _name = 'hr.hospital.doctor'
    _inherit = ['hospital.medic.info']
    _description = 'Лікар'
    _order = 'name'

    name = fields.Char(string="Ім'я", required=True)
    specialty = fields.Char(string='Спеціальність')
    phone = fields.Char(string='Телефон')
    category_id = fields.Many2one(
        comodel_name='hospital.doctor.category',
        string='Категорія',
    )
    supervisor_id = fields.Many2one(
        comodel_name='hr.hospital.doctor',
        string='Лікар, що спостерігає',
    )
    active = fields.Boolean(default=True)
