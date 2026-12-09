from odoo import api, fields, models


class HospitalDoctorHistory(models.Model):
    _name = 'hospital.doctor.history'
    _description = 'Історія персональних лікарів'
    _order = 'assign_date desc, id desc'
    _rec_names_search = ['patient_id', 'doctor_id']

    patient_id = fields.Many2one(
        comodel_name='hr.hospital.patient',
        string='Пацієнт',
        required=True,
        ondelete='cascade',
    )
    doctor_id = fields.Many2one(
        comodel_name='hr.hospital.doctor',
        string='Лікар',
        required=True,
        ondelete='restrict',
    )
    assign_date = fields.Date(
        string='Дата призначення',
        required=True,
        default=fields.Date.context_today,
    )
    change_date = fields.Date(string='Дата зміни лікаря')
    active = fields.Boolean(string='Активний', default=True)

    @api.onchange('assign_date', 'change_date')
    def _onchange_change_date(self):
        if (self.assign_date and self.change_date
                and self.change_date < self.assign_date):
            return {
                'warning': {
                    'title': self.env._('Некоректні дати'),
                    'message': self.env._(
                        'Дата зміни лікаря не може бути раніше ніж '
                        'дата призначення'
                    ),
                },
            }
        return None

    @api.depends(
        'patient_id.name',
        'doctor_id.name',
        'doctor_id.category_id.name',
        'assign_date',
    )
    def _compute_display_name(self):
        for record in self:
            category = record.doctor_id.category_id.name or ''
            date = fields.Date.to_string(record.assign_date) or ''
            record.display_name = (
                f"{record.patient_id.name or ''} - "
                f"{record.doctor_id.name or ''} ({category}) {date}"
            )
