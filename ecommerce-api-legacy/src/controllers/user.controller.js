function createUserController({ db, userModel, enrollmentModel, paymentModel }) {
    return {
        // Remove pagamentos e matrículas do usuário na mesma transação: nada fica órfão.
        deleteUser(userId) {
            return db.transaction(async () => {
                await paymentModel.deleteByUserId(userId);
                await enrollmentModel.deleteByUserId(userId);
                await userModel.deleteById(userId);
            });
        },
    };
}

module.exports = { createUserController };
