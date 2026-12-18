from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from odoo import Command, api, fields, models


class DiseaseReportWizard(models.TransientModel):
    """Звіт по хворобах: візити, згруповані за хворобою.

    Відкривається з меню «Друк» у списку та формі лікарів.
    Усі поля необов'язкові: порожній візард показує всі візити.
    """
    _name = 'hr.hospital.disease.report.wizard'
    _description = 'Звіт по хворобах'

    doctor_ids = fields.Many2many(
        comodel_name='hr.hospital.doctor',
        string='Лікарі',
    )
    disease_ids = fields.Many2many(
        comodel_name='hr.hospital.disease',
        string='Хвороби',
    )
    date_from = fields.Date(string='Дата з')
    date_to = fields.Date(string='Дата по')

    @api.model
    def default_get(self, fields_list):
        """Підставляємо лікарів, виділених у списку (або відкритого у формі)."""
        res = super().default_get(fields_list)
        context = self.env.context
        if (context.get('active_model') == 'hr.hospital.doctor'
                and context.get('active_ids')
                and 'doctor_ids' in fields_list):
            res['doctor_ids'] = [Command.set(context['active_ids'])]
        return res

    def _local_day_start_utc(self, day):
        """Початок дня в часовому поясі користувача, у UTC без tzinfo."""
        user_tz = ZoneInfo(self.env.user.tz or 'UTC')
        local_start = datetime.combine(day, time.min, tzinfo=user_tz)
        return local_start.astimezone(ZoneInfo('UTC')).replace(tzinfo=None)

    def _get_visit_domain(self):
        self.ensure_one()
        domain = []
        if self.doctor_ids:
            domain.append(('doctor_id', 'in', self.doctor_ids.ids))
        if self.disease_ids:
            # child_of: вибрана категорія разом з усіма підкатегоріями.
            domain.append(('disease_id', 'child_of', self.disease_ids.ids))
        if self.date_from:
            domain.append((
                'planned_datetime', '>=',
                self._local_day_start_utc(self.date_from),
            ))
        if self.date_to:
            # Початок НАСТУПНОГО дня і строге «<»: візит останнього дня
            # о 14:00 (і до 23:59) теж потрапляє у звіт.
            domain.append((
                'planned_datetime', '<',
                self._local_day_start_utc(self.date_to + timedelta(days=1)),
            ))
        return domain

    def action_show_report(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': self.env._('Звіт по хворобах'),
            'res_model': 'hr.hospital.visit',
            'view_mode': 'list,pivot,graph,form',
            'domain': self._get_visit_domain(),
            # group_by у контексті: список одразу згрупований за хворобою.
            'context': {'group_by': ['disease_id'], 'create': False},
            'target': 'current',
        }
