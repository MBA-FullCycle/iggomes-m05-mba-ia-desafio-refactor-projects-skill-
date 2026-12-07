const PAYMENT_STATUS = Object.freeze({ PAID: 'PAID', DENIED: 'DENIED' });
// Regra simulada do gateway: cartões iniciados por este prefixo são aprovados.
const APPROVED_CARD_PREFIX = '4';

function createPaymentModel(db) {
    return {
        create: (enrollmentId, amount, status) =>
            db.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [enrollmentId, amount, status]),
        deleteByUserId: (userId) => db.run(
            'DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)', [userId]),
    };
}

module.exports = { createPaymentModel, PAYMENT_STATUS, APPROVED_CARD_PREFIX };
