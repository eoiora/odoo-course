from odoo import api, fields, models
from odoo.exceptions import ValidationError


class HrHospitalDisease(models.Model):
    _name = 'hr.hospital.disease'
    _description = 'Вид захворювання'
    _rec_name = 'complete_name'
    _order = 'complete_name'

    name = fields.Char(string='Назва', required=True)
    complete_name = fields.Char(
        string='Повна назва',
        compute='_compute_complete_name',
        recursive=True,
        store=True,
    )
    parent_id = fields.Many2one(
        comodel_name='hr.hospital.disease',
        string='Батьківська категорія',
        index=True,
        ondelete='restrict',
    )
    child_ids = fields.One2many(
        comodel_name='hr.hospital.disease',
        inverse_name='parent_id',
        string='Підкатегорії',
    )
    description = fields.Text(string='Опис')
    active = fields.Boolean(default=True)

    @api.depends('name', 'parent_id.complete_name')
    def _compute_complete_name(self):
        for disease in self:
            if disease.parent_id:
                disease.complete_name = (
                    f'{disease.parent_id.complete_name} / {disease.name}'
                )
            else:
                disease.complete_name = disease.name

    @api.depends_context('hierarchical_naming')
    def _compute_display_name(self):
        """Повна назва скрізь, крім дерева в бічній панелі.

        Бічна панель (searchpanel) сама передає контекст
        hierarchical_naming=False: дерево вже показує вкладеність,
        тож там достатньо короткої назви.
        """
        if self.env.context.get('hierarchical_naming', True):
            return super()._compute_display_name()
        for disease in self:
            disease.display_name = disease.name

    @api.constrains('parent_id')
    def _check_parent_id(self):
        if self._has_cycle():
            raise ValidationError(self.env._(
                'Хвороба не може бути батьківською сама для себе '
                '(виявлено циклічну ієрархію).'
            ))
