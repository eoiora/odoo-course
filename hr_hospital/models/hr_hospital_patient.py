from odoo import api, fields, models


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
    doctor_history_ids = fields.One2many(
        comodel_name='hospital.doctor.history',
        inverse_name='patient_id',
        string='Історія персональних лікарів',
    )
    visit_ids = fields.One2many(
        comodel_name='hr.hospital.visit',
        inverse_name='patient_id',
        string='Візити',
    )
    visit_count = fields.Integer(
        string='Кількість візитів',
        compute='_compute_visit_count',
    )
    insurance_number = fields.Char(
        string='Номер страхового поліса',
        size=20,
    )
    active = fields.Boolean(default=True)

    @api.depends('visit_ids')
    def _compute_visit_count(self):
        for patient in self:
            patient.visit_count = len(patient.visit_ids)

    def action_view_visits(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': self.env._('Візити: %s', self.name),
            'res_model': 'hr.hospital.visit',
            'view_mode': 'list,form,calendar',
            'domain': [('patient_id', '=', self.id)],
            'context': {'default_patient_id': self.id},
        }

    def action_create_visit(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': self.env._('Новий візит'),
            'res_model': 'hr.hospital.visit',
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'new',
            'context': {
                'default_patient_id': self.id,
                'default_doctor_id': self.doctor_id.id,
            },
        }
