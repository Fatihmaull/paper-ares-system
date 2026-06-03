"""Anchor vulnerability templates for corpus v0.1 seeding."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class VulnTemplate:
    class_id: str
    name: str
    vulnerable: str
    patched: str
    has_cpi_graph: bool = False
    token2022: bool = False


# Base templates — variants expand to ≥200 pairs
TEMPLATES: list[VulnTemplate] = [
    VulnTemplate(
        "signer_check",
        "missing_signer",
        vulnerable="""use anchor_lang::prelude::*;

#[program]
pub mod example {
    use super::*;
    pub fn withdraw(ctx: Context<Withdraw>, amount: u64) -> Result<()> {
        let vault = &mut ctx.accounts.vault;
        vault.balance = vault.balance.checked_sub(amount).unwrap();
        Ok(())
    }
}

#[derive(Accounts)]
pub struct Withdraw<'info> {
    pub authority: AccountInfo<'info>,
    #[account(mut)]
    pub vault: Account<'info, Vault>,
}

#[account]
pub struct Vault {
    pub balance: u64,
}
""",
        patched="""use anchor_lang::prelude::*;

#[program]
pub mod example {
    use super::*;
    pub fn withdraw(ctx: Context<Withdraw>, amount: u64) -> Result<()> {
        let vault = &mut ctx.accounts.vault;
        vault.balance = vault.balance.checked_sub(amount).ok_or(ProgramError::ArithmeticOverflow)?;
        Ok(())
    }
}

#[derive(Accounts)]
pub struct Withdraw<'info> {
    pub authority: Signer<'info>,
    #[account(mut, has_one = authority)]
    pub vault: Account<'info, Vault>,
}

#[account]
pub struct Vault {
    pub authority: Pubkey,
    pub balance: u64,
}
""",
    ),
    VulnTemplate(
        "account_validation",
        "missing_owner_check",
        vulnerable="""#[derive(Accounts)]
pub struct Transfer<'info> {
    #[account(mut)]
    pub from: Account<'info, TokenAccount>,
    #[account(mut)]
    pub to: Account<'info, TokenAccount>,
}
""",
        patched="""#[derive(Accounts)]
pub struct Transfer<'info> {
    #[account(mut, constraint = from.owner == authority.key())]
    pub from: Account<'info, TokenAccount>,
    #[account(mut, constraint = to.owner == authority.key())]
    pub to: Account<'info, TokenAccount>,
    pub authority: Signer<'info>,
}
""",
    ),
    VulnTemplate(
        "cpi_safety",
        "unchecked_cpi_program",
        vulnerable="""pub fn invoke_external(ctx: Context<InvokeExternal>) -> Result<()> {
    let cpi_ctx = CpiContext::new(
        ctx.accounts.external_program.to_account_info(),
        vec![ctx.accounts.user.to_account_info()],
    );
    external::cpi::do_action(cpi_ctx)?;
    Ok(())
}
""",
        patched="""pub fn invoke_external(ctx: Context<InvokeExternal>) -> Result<()> {
    require!(
        ctx.accounts.external_program.key() == EXPECTED_PROGRAM_ID,
        ErrorCode::InvalidProgram
    );
    let cpi_ctx = CpiContext::new(
        ctx.accounts.external_program.to_account_info(),
        vec![ctx.accounts.user.to_account_info()],
    );
    external::cpi::do_action(cpi_ctx)?;
    Ok(())
}
""",
        has_cpi_graph=True,
    ),
    VulnTemplate(
        "arithmetic_overflow",
        "unchecked_add",
        vulnerable="""pub fn deposit(ctx: Context<Deposit>, amount: u64) -> Result<()> {
    let vault = &mut ctx.accounts.vault;
    vault.balance = vault.balance + amount;
    Ok(())
}
""",
        patched="""pub fn deposit(ctx: Context<Deposit>, amount: u64) -> Result<()> {
    let vault = &mut ctx.accounts.vault;
    vault.balance = vault.balance.checked_add(amount).ok_or(ProgramError::ArithmeticOverflow)?;
    Ok(())
}
""",
    ),
    VulnTemplate(
        "account_validation",
        "token2022_extension",
        vulnerable="""#[account]
pub struct Mint2022 {
    pub mint: Pubkey,
}
""",
        patched="""#[account]
pub struct Mint2022 {
    pub mint: Pubkey,
    pub transfer_hook: Option<Pubkey>,
}
""",
        token2022=True,
    ),
]
