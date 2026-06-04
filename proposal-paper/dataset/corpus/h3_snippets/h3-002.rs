#[derive(Accounts)]
pub struct Withdraw<'info> {
    pub authority: AccountInfo<'info>,
    #[account(mut)]
    pub vault: Account<'info, Vault>,
}
pub fn external_call(ctx: Context<External>) -> Result<()> {
    let cpi = CpiContext::new(ctx.accounts.program.to_account_info(), vec![]);
    external::cpi::run(cpi)?;
    Ok(())
}
