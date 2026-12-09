from dateutil.relativedelta import relativedelta

from odoo import api, fields, models


class HospitalMedicInfo(models.AbstractModel):
    _name = 'hospital.medic.info'
    _description = 'Медичні дані'

    blood_type = fields.Selection(
        selection=[
            ('o_pos', 'O(I) Rh+'),
            ('o_neg', 'O(I) Rh-'),
            ('a_pos', 'A(II) Rh+'),
            ('a_neg', 'A(II) Rh-'),
            ('b_pos', 'B(III) Rh+'),
            ('b_neg', 'B(III) Rh-'),
            ('ab_pos', 'AB(IV) Rh+'),
            ('ab_neg', 'AB(IV) Rh-'),
        ],
        string='Група крові',
    )
    gender = fields.Selection(
        selection=[
            ('male', 'Чоловік'),
            ('female', 'Жінка'),
        ],
        string='Стать',
    )
    birth_date = fields.Date(string='Дата народження')
    age = fields.Integer(
        string='Вік',
        compute='_compute_age',
    )

    @api.depends('birth_date')
    def _compute_age(self):
        today = fields.Date.context_today(self)
        for record in self:
            if record.birth_date:
                record.age = relativedelta(today, record.birth_date).years
            else:
                record.age = 0
