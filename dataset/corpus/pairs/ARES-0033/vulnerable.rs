pub fn invoke_external(ctx: Context<InvokeExternal>) -> Result<()> {
    let cpi_ctx = CpiContext::new(
        ctx.accounts.external_program.to_account_info(),
        vec![ctx.accounts.user.to_account_info()],
    );
    external::cpi::do_action(cpi_ctx)?;
    Ok(())
}
