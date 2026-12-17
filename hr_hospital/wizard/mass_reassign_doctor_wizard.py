from odoo import Command, api, fields, models


class MassReassignDoctorWizard(models.TransientModel):
    _name = 'mass.reassign.doctor.wizard'
    _description = 'Масове перепризначення персонального лікаря'

    patient_ids = fields.Many2many(
        comodel_name='hr.hospital.patient',
        string='Пацієнти',
    )
    doctor_id = fields.Many2one(
        comodel_name='hr.hospital.doctor',
        string='Новий лікар',
        required=True,
    )
    change_date = fields.Date(
        string='Дата зміни',
        default=fields.Date.context_today,
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        context = self.env.context
        if (context.get('active_model') == 'hr.hospital.patient'
                and 'patient_ids' in fields_list):
            res['patient_ids'] = [Command.set(context.get('active_ids', []))]
        return res

    def action_apply(self):
        self.ensure_one()
        history_model = self.env['hospital.doctor.history']
        change_date = self.change_date or fields.Date.context_today(self)
        for patient in self.patient_ids:
            current = history_model.search([
                ('patient_id', '=', patient.id),
                ('active', '=', True),
            ])
            current.write({
                'change_date': change_date,
                'active': False,
            })
            history_model.create({
                'patient_id': patient.id,
                'doctor_id': self.doctor_id.id,
                'assign_date': change_date,
            })
        self.patient_ids.write({'doctor_id': self.doctor_id.id})
        return {'type': 'ir.actions.act_window_close'}
