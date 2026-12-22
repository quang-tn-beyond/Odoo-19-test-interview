from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, new_test_user, tagged


@tagged('post_install', '-at_install')
class TestFineWeight(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.env['product.product'].create({
            'name': 'Fine Weight Test Product',
            'is_storable': True,
            'tracking': 'lot',
        })

    def _create_lot(self, name, **values):
        lot_values = {
            'name': name,
            'product_id': self.product.id,
            'net_weight': 100.0,
            'purity': 75.0,
        }
        lot_values.update(values)
        return self.env['stock.lot'].create(lot_values)

    def test_fine_weight_formula_boundaries_and_recompute(self):
        lot = self._create_lot('LOT-FINE-WEIGHT-COMPUTE')
        self.assertAlmostEqual(lot.fine_weight, 75.0)

        lot.write({'purity': 0.0})
        self.assertAlmostEqual(lot.fine_weight, 0.0)

        lot.write({'purity': 100.0})
        self.assertAlmostEqual(lot.fine_weight, lot.net_weight)

        lot.write({'purity': 50.0})
        self.assertAlmostEqual(lot.fine_weight, 50.0)

    def test_invalid_purity_is_rejected_on_create_and_write(self):
        lot = self._create_lot('LOT-FINE-WEIGHT-INVALID')
        for index, purity in enumerate((100.01, -1.0)):
            with self.subTest(purity=purity):
                with self.assertRaises(ValidationError):
                    lot.write({'purity': purity})
                self.assertAlmostEqual(lot.purity, 75.0)

                with self.assertRaises(ValidationError):
                    self._create_lot(
                        'LOT-FINE-WEIGHT-INVALID-CREATE-%s' % index,
                        purity=purity,
                    )

    def test_negative_net_weight_is_rejected_on_create_and_write(self):
        lot = self._create_lot('LOT-FINE-WEIGHT-NEGATIVE')
        with self.assertRaises(ValidationError):
            lot.write({'net_weight': -1.0})
        self.assertAlmostEqual(lot.net_weight, 100.0)

        with self.assertRaises(ValidationError):
            self._create_lot(
                'LOT-FINE-WEIGHT-NEGATIVE-CREATE',
                net_weight=-1.0,
            )

    def test_purity_access_requires_manager_group(self):
        regular_user = new_test_user(
            self.env,
            login='fine_weight_regular',
            groups='stock.group_stock_user',
        )
        lot = self.env['stock.lot'].with_user(regular_user).create({
            'name': 'LOT-FINE-WEIGHT-REGULAR-USER',
            'product_id': self.product.id,
        })
        lot.write({'net_weight': 10.0})
        with self.assertRaises(ValidationError):
            lot.write({'purity': 75.0})

        manager_user = new_test_user(
            self.env,
            login='fine_weight_manager',
            groups='x_lot_fine_weight.group_x_lot_purity_manager',
        )
        lot.with_user(manager_user).write({'purity': 75.0})
        self.assertAlmostEqual(lot.purity, 75.0)
