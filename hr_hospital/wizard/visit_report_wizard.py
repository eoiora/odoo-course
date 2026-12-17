from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from odoo import Command, api, fields, models


class VisitReportWizard(models.TransientModel):
    _name = 'visit.report.wizard'
    _description = 'Звіт по візитах пацієнтів'

    doctor_ids = fields.Many2many(
        comodel_name='hr.hospital.doctor',
        string='Лікарі',
    )
    patient_ids = fields.Many2many(
        comodel_name='hr.hospital.patient',
        string='Пацієнти',
    )
    date_from = fields.Date(string='Початок періоду')
    date_to = fields.Date(string='Кінець періоду')
    only_done = fields.Boolean(string='Лише завершені візити')
    disease_id = fields.Many2one(
        comodel_name='hr.hospital.disease',
        string='Хвороба',
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        context = self.env.context
        active_model = context.get('active_model')
        active_ids = context.get('active_ids') or []
        if (active_model == 'hr.hospital.doctor'
                and 'doctor_ids' in fields_list):
            res['doctor_ids'] = [Command.set(active_ids)]
        elif (active_model == 'hr.hospital.patient'
                and 'patient_ids' in fields_list):
            res['patient_ids'] = [Command.set(active_ids)]
        return res

    def _local_day_start_utc(self, day):
        """Початок дня ``day`` у часовому поясі користувача, переведений
        в UTC без tzinfo — так, як Odoo зберігає Datetime у базі."""
        user_tz = ZoneInfo(self.env.user.tz or 'UTC')
        local_start = datetime.combine(day, time.min, tzinfo=user_tz)
        return local_start.astimezone(ZoneInfo('UTC')).replace(tzinfo=None)

    def _get_visit_domain(self):
        self.ensure_one()
        domain = []
        if self.doctor_ids:
            domain.append(('doctor_id', 'in', self.doctor_ids.ids))
        if self.patient_ids:
            domain.append(('patient_id', 'in', self.patient_ids.ids))
        if self.disease_id:
            domain.append(('disease_id', 'child_of', self.disease_id.id))
        if self.only_done:
            domain.append(('state', '=', 'done'))
        if self.date_from:
            domain.append((
                'planned_datetime', '>=',
                self._local_day_start_utc(self.date_from),
            ))
        if self.date_to:
            # Беремо початок НАСТУПНОГО дня і строге «<», щоб у вибірку
            # потрапив увесь останній день періоду, а не лише 00:00.
            domain.append((
                'planned_datetime', '<',
                self._local_day_start_utc(self.date_to + timedelta(days=1)),
            ))
        return domain

    def action_show_visits(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': self.env._('Звіт по візитах'),
            'res_model': 'hr.hospital.visit',
            'view_mode': 'list,form',
            'domain': self._get_visit_domain(),
            'context': {'create': False},
            'target': 'current',
        }
