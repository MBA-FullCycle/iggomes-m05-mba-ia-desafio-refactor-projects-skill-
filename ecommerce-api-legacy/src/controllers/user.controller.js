// Mensagem mantida por contrato (corpo da resposta original).
const MSG_USER_DELETED = 'Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.';

function createUserController({ db, userModel, enrollmentModel, paymentModel }) {
    return {
        // Exclui o usuário e seus filhos (pagamentos e matrículas) numa só transação.
        async deleteUser(id) {
            await db.transaction(async () => {
                await paymentModel.deleteByUserId(id);
                await enrollmentModel.deleteByUserId(id);
                await userModel.deleteById(id);
            });
            return MSG_USER_DELETED;
        },
    };
}

module.exports = { createUserController };
