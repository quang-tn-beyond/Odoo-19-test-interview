from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools import float_compare


class StockLot(models.Model):
    _inherit = 'stock.lot'

    net_weight = fields.Float(
        string='Khối lượng tịnh (g)',
        digits=(16, 4),
    )
    purity = fields.Float(
        string='Hàm lượng (%)',
        digits=(16, 2),
    )
    fine_weight = fields.Float(
        string='Khối lượng tinh (g)',
        digits=(16, 4),
        compute='_compute_fine_weight',
        store=True,
        readonly=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        default_purity = self.default_get(['purity']).get('purity', 0.0)
        if any(
            float_compare(
                vals.get('purity', default_purity) or 0.0,
                0.0,
                precision_digits=2,
            ) != 0
            for vals in vals_list
        ):
            self._check_purity_update_access()
        return super().create(vals_list)

    def write(self, vals):
        if 'purity' in vals:
            new_purity = vals['purity'] or 0.0
            if any(
                float_compare(lot.purity, new_purity, precision_digits=2) != 0
                for lot in self
            ):
                self._check_purity_update_access()
        return super().write(vals)

    def _check_purity_update_access(self):
        if not self.env.su and not self.env.user.has_group(
            'x_lot_fine_weight.group_x_lot_purity_manager',
        ):
            raise ValidationError(self.env._(
                'Chỉ người thuộc nhóm "Quản lý hàm lượng" mới được nhập hoặc chỉnh sửa hàm lượng.',
            ))

    @api.constrains('purity')
    def _check_purity_range(self):
        for lot in self:
            if not 0 <= lot.purity <= 100:
                raise ValidationError(self.env._(
                    'Hàm lượng của lô "%(lot)s" phải nằm trong khoảng từ 0%% đến 100%%. Giá trị hiện tại: %(value)s.',
                    lot=lot.name,
                    value=lot.purity,
                ))

    @api.constrains('net_weight')
    def _check_net_weight_non_negative(self):
        for lot in self:
            if lot.net_weight < 0:
                raise ValidationError(self.env._(
                    'Khối lượng tịnh của lô "%(lot)s" không được âm. Giá trị hiện tại: %(value)s g.',
                    lot=lot.name,
                    value=lot.net_weight,
                ))

    @api.depends('net_weight', 'purity')
    def _compute_fine_weight(self):
        for lot in self:
            lot.fine_weight = lot.net_weight * lot.purity / 100
