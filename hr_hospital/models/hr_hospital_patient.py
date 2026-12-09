from odoo import fields, models


class HrHospitalPatient(models.Model):
    _name = 'hr.hospital.patient'
    _inherit = ['hospital.medic.info']
    _description = 'Пацієнт'
    _order = 'name'

    name = fields.Char(string="Ім'я", required=True)
    phone = fields.Char(string='Телефон')
    doctor_id = fields.Many2one(
        comodel_name='hr.hospital.doctor',
        string='Персональний лікар',
    )
    active = fields.Boolean(default=True)
