from odoo import api, fields, models
from odoo.exceptions import ValidationError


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
        group_expand='_read_group_category_ids',
    )
    user_id = fields.Many2one(
        comodel_name='res.users',
        string='Користувач системи',
    )
    is_intern = fields.Boolean(
        string='Лікар є інтерном',
        compute='_compute_is_intern',
        store=True,
    )
    mentor_id = fields.Many2one(
        comodel_name='hr.hospital.doctor',
        string='Ментор',
    )
    mentor_phone = fields.Char(
        string='Телефон ментора',
        related='mentor_id.phone',
    )
    mentor_specialty = fields.Char(
        string='Спеціальність ментора',
        related='mentor_id.specialty',
    )
    mentor_category_id = fields.Many2one(
        string='Кваліфікація ментора',
        related='mentor_id.category_id',
    )
    intern_ids = fields.One2many(
        comodel_name='hr.hospital.doctor',
        inverse_name='mentor_id',
        string='Інтерни',
    )
    visit_ids = fields.One2many(
        comodel_name='hr.hospital.visit',
        inverse_name='doctor_id',
        string='Візити',
    )
    patient_ids = fields.One2many(
        comodel_name='hr.hospital.patient',
        inverse_name='doctor_id',
        string='Пацієнти',
    )
    active = fields.Boolean(default=True)

    @api.model
    def _read_group_category_ids(self, categories, domain):
        """Показувати в канбані всі кваліфікації, навіть порожні."""
        return categories.search([])

    @api.depends('category_id.is_intern')
    def _compute_is_intern(self):
        """Ознака «Лікар є інтерном» береться з булевого поля
        ``is_intern`` на кваліфікації лікаря (hospital.doctor.category).

        Альтернативою було порівнювати категорію з майстер-записом через
        ``self.env.ref('hr_hospital.doctor_category_intern')``. Ми від неї
        відмовились: такий код ламається, щойно запис перейменують,
        видалять або створять ще одну «інтернську» кваліфікацію. Булеве
        поле на кваліфікації не залежить від XML ID і назви, а
        адміністратор може сам позначити будь-яку категорію як інтернську.
        """
        for doctor in self:
            doctor.is_intern = doctor.category_id.is_intern

    @api.onchange('is_intern')
    def _onchange_is_intern(self):
        if not self.is_intern:
            self.mentor_id = False

    @api.constrains('mentor_id')
    def _check_mentor(self):
        for doctor in self:
            if not doctor.mentor_id:
                continue
            if doctor.mentor_id == doctor:
                raise ValidationError(self.env._(
                    'Лікар не може бути ментором сам собі.'
                ))
            if doctor.mentor_id.is_intern:
                raise ValidationError(self.env._(
                    'Ментором не може бути лікар-інтерн: %s.',
                    doctor.mentor_id.name,
                ))

    def action_create_visit(self):
        """Швидке створення візиту до лікаря (той самий механізм, що й
        у пацієнта — див. коментар у формі пацієнта, розділ 6)."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': self.env._('Новий візит'),
            'res_model': 'hr.hospital.visit',
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'new',
            'context': {'default_doctor_id': self.id},
        }
