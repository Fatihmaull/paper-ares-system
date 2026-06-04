pub fn withdraw(ctx: Context<Withdraw>, amount: u64) -> Result<()> {
    let vault = &mut ctx.accounts.vault;
    vault.balance = vault.balance + amount;
    Ok(())
}
pub fn invoke_external(ctx: Context<InvokeExternal>) -> Result<()> {
    let cpi_ctx = CpiContext::new(ctx.accounts.external_program.to_account_info(), vec![]);
    external::cpi::do_action(cpi_ctx)?;
    Ok(())
}
