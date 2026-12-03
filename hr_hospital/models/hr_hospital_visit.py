from odoo import api, fields, models


class HrHospitalVisit(models.Model):
    _name = 'hr.hospital.visit'
    _description = 'Візит пацієнта'
    _order = 'visit_date desc'

    name = fields.Char(
        string='Візит',
        compute='_compute_name',
        store=True,
    )
    patient_id = fields.Many2one(
        comodel_name='hr.hospital.patient',
        string='Пацієнт',
        required=True,
    )
    doctor_id = fields.Many2one(
        comodel_name='hr.hospital.doctor',
        string='Лікар',
        required=True,
    )
    disease_id = fields.Many2one(
        comodel_name='hr.hospital.disease',
        string='Діагноз',
    )
    visit_date = fields.Datetime(
        string='Дата візиту',
        default=fields.Datetime.now,
        required=True,
    )
    notes = fields.Text(string='Примітки')

    @api.depends('patient_id.name', 'visit_date')
    def _compute_name(self):
        for visit in self:
            date = ''
            if visit.visit_date:
                date = visit.visit_date.strftime('%Y-%m-%d %H:%M')
            visit.name = f"{visit.patient_id.name or ''} {date}".strip()
