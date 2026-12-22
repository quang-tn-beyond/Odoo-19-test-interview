from odoo import api, fields, models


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

    @api.depends('net_weight', 'purity')
    def _compute_fine_weight(self):
        for lot in self:
            lot.fine_weight = lot.net_weight * lot.purity / 100
