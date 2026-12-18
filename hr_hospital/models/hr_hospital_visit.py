from odoo import api, fields, models
from odoo.exceptions import UserError


class HrHospitalVisit(models.Model):
    _name = 'hr.hospital.visit'
    _inherit = ['mail.thread']
    _description = 'Візит пацієнта'
    _order = 'planned_datetime desc'

    PROTECTED_FIELDS = ('planned_datetime', 'visit_datetime', 'doctor_id')

    name = fields.Char(
        string='Візит',
        compute='_compute_name',
        store=True,
    )
    state = fields.Selection(
        selection=[
            ('planned', 'Заплановано'),
            ('done', 'Завершено'),
            ('cancelled', 'Скасовано'),
        ],
        string='Статус візиту',
        default='planned',
        required=True,
        tracking=True,
    )
    planned_datetime = fields.Datetime(
        string='Запланована дата та час',
        default=fields.Datetime.now,
        required=True,
    )
    visit_datetime = fields.Datetime(string='Фактична дата та час')
    doctor_id = fields.Many2one(
        comodel_name='hr.hospital.doctor',
        string='Лікар',
        required=True,
        tracking=True,
    )
    patient_id = fields.Many2one(
        comodel_name='hr.hospital.patient',
        string='Пацієнт',
        required=True,
    )
    disease_id = fields.Many2one(
        comodel_name='hr.hospital.disease',
        string='Хвороба',
    )
    summary = fields.Html(string='Епікриз')
    active = fields.Boolean(default=True)
    same_disease_visit_count = fields.Integer(
        string='Візити з цією хворобою',
        compute='_compute_same_disease_visit_count',
    )

    @api.depends('patient_id.name', 'planned_datetime')
    def _compute_name(self):
        for visit in self:
            date = ''
            if visit.planned_datetime:
                date = visit.planned_datetime.strftime('%Y-%m-%d %H:%M')
            visit.name = f"{visit.patient_id.name or ''} {date}".strip()

    @api.depends('disease_id')
    def _compute_same_disease_visit_count(self):
        for visit in self:
            if visit.disease_id:
                visit.same_disease_visit_count = self.search_count([
                    ('disease_id', '=', visit.disease_id.id),
                ])
            else:
                visit.same_disease_visit_count = 0

    def action_view_same_disease_visits(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': self.env._('Візити: %s', self.disease_id.display_name),
            'res_model': 'hr.hospital.visit',
            'view_mode': 'list,form',
            'domain': [('disease_id', '=', self.disease_id.id)],
            'context': {'create': False},
        }

    def write(self, vals):
        done_visits = self.filtered(lambda v: v.state == 'done')
        if done_visits:
            if any(field in vals for field in self.PROTECTED_FIELDS):
                raise UserError(self.env._(
                    'Не можна змінювати дату, час або лікаря візиту, '
                    'що вже відбувся.'
                ))
            if 'active' in vals and not vals['active']:
                raise UserError(self.env._(
                    'Не можна архівувати візит, що вже відбувся.'
                ))
        return super().write(vals)

    @api.ondelete(at_uninstall=False)
    def _unlink_except_done(self):
        if any(visit.state == 'done' for visit in self):
            raise UserError(self.env._(
                'Не можна видаляти візит, що вже відбувся.'
            ))

    def action_done(self):
        self.write({
            'state': 'done',
            'visit_datetime': fields.Datetime.now(),
        })

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_plan(self):
        self.write({'state': 'planned'})

    @api.model
    def _cron_cancel_overdue_visits(self):
        """Скасовує заплановані візити, час яких уже минув.

        Метод моделі (@api.model): працює не з виділеними записами,
        а сам шукає прострочені через search. Його викликають і
        серверна дія (кнопка в «Діях» списку), і щоденний cron.
        Повертає кількість скасованих візитів.
        """
        overdue = self.search([
            ('state', '=', 'planned'),
            ('planned_datetime', '<', fields.Datetime.now()),
        ])
        overdue.action_cancel()
        return len(overdue)
