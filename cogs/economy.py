"""
Economia Cog — Sistema de monedas para Aki.

Comandos:
    !diario   — Reclama recompensa diaria (con racha)
    !saldo    — Consulta tu balance o el de otro usuario
    !top-eco  — Leaderboard de monedas del servidor
    !tienda   — Tienda de titulos comprables con monedas
    !comprar  — Compra un titulo de la tienda
    !dar      — Transfiere monedas a otro usuario (admin)
"""

import discord
from discord.ext import commands
from datetime import datetime, timezone

from config import BOT_COLOR, BOT_COLOR_SUCCESS, BOT_COLOR_ERROR, BOT_COLOR_WARNING
from utils.embeds import ruki_embed, error_embed


# ── Catálogo de la tienda ────────────────────────────────────────────────────
SHOP_ITEMS = [
    {"id": "curioso",    "name": "Curioso Oficial",    "price": 500,  "description": "Para los que preguntan TODO"},
    {"id": "leyenda",    "name": "Leyenda del Server", "price": 1500, "description": "Solo los mejores lo tienen"},
    {"id": "pro",        "name": "Pro de Verdad",      "price": 800,  "description": "Se creen que saben mucho"},
    {"id": "vip",        "name": "VIP Absoluto",       "price": 2500, "description": "El mas exclusivo del server"},
    {"id": "newbie",     "name": "Eterno Newbie",      "price": 50,   "description": "Siempre aprendiendo algo"},
    {"id": "noctambulo", "name": "Noctambulo",         "price": 700,  "description": "Vida nocturna garantizada"},
    {"id": "trol",       "name": "Trol Certificado",   "price": 999,  "description": "Oficialmente un trol"},
]


class Economy(commands.Cog, name="Economy"):
    """Sistema de economia con monedas, rachas y tienda de titulos."""

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # ── !diario ──────────────────────────────────────────────────────────────

    @commands.command(name="diario", aliases=["daily"],
                      help="Reclama tu recompensa diaria de monedas. La racha te da bonus extra.")
    @commands.guild_only()
    @commands.cooldown(1, 10, commands.BucketType.user)
    async def diario(self, ctx: commands.Context):
        success, earned, streak, balance = await self.bot.db.claim_daily(
            ctx.author.id, ctx.guild.id
        )

        if not success:
            embed = discord.Embed(
                title="Ya reclamaste hoy",
                description=(
                    "Ya cobraste tu recompensa hoy. Vuelve manana.\n\n"
                    f"Saldo actual: **{balance:,} monedas**"
                ),
                color=BOT_COLOR_WARNING,
            )
            embed.set_footer(text="Aki - Aprendiz Digital")
            return await ctx.reply(embed=embed, mention_author=False)

        streak_text = ""
        if streak >= 7:
            streak_text = f"Racha de **{streak} dias** — impresionante constancia."
        elif streak >= 3:
            streak_text = f"Racha de **{streak} dias** — vas bien."
        elif streak == 1:
            streak_text = "Primer dia de racha. Manana vuelves, verdad?"
        else:
            streak_text = f"Racha de **{streak} dias**."

        embed = discord.Embed(
            title="Recompensa diaria reclamada",
            description=(
                f"**+{earned:,} monedas** han sido anadidas a tu cuenta.\n\n"
                f"{streak_text}\n\n"
                f"Saldo total: **{balance:,} monedas**"
            ),
            color=BOT_COLOR_SUCCESS,
            timestamp=datetime.now(timezone.utc),
        )
        embed.set_author(name=ctx.author.display_name, icon_url=ctx.author.display_avatar.url)
        embed.set_footer(text="Aki - Aprendiz Digital")
        await ctx.reply(embed=embed, mention_author=False)

    # ── !saldo ───────────────────────────────────────────────────────────────

    @commands.command(name="saldo", aliases=["bal", "monedas"],
                      help="Consulta cuantas monedas tienes (o las de otro usuario).")
    @commands.guild_only()
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def saldo(self, ctx: commands.Context, usuario: discord.Member = None):
        target = usuario or ctx.author
        eco = await self.bot.db.get_economy(target.id, ctx.guild.id)
        coins = eco["coins"]
        streak = eco.get("streak", 0)
        last_daily = eco.get("last_daily", "Nunca")

        embed = discord.Embed(
            title=f"Saldo de {target.display_name}",
            color=BOT_COLOR,
            timestamp=datetime.now(timezone.utc),
        )
        embed.set_thumbnail(url=target.display_avatar.url)
        embed.add_field(name="Monedas", value=f"**{coins:,}**", inline=True)
        embed.add_field(name="Racha diaria", value=f"**{streak} dias**", inline=True)
        embed.add_field(name="Ultimo diario", value=last_daily or "Nunca", inline=True)
        embed.set_footer(text="Aki - Aprendiz Digital")
        await ctx.reply(embed=embed, mention_author=False)

    # ── !top-eco ─────────────────────────────────────────────────────────────

    @commands.command(name="top-eco", aliases=["ricos", "topeco"],
                      help="Muestra los usuarios con mas monedas del servidor.")
    @commands.guild_only()
    @commands.cooldown(1, 10, commands.BucketType.guild)
    async def top_eco(self, ctx: commands.Context):
        entries = await self.bot.db.get_economy_leaderboard(ctx.guild.id, limit=10)
        if not entries:
            return await ctx.reply(
                embed=error_embed("Nadie tiene monedas todavia. Usa !diario para empezar."),
                mention_author=False,
            )

        medals = ["1.", "2.", "3."]
        lines = []
        for i, row in enumerate(entries):
            member = ctx.guild.get_member(row["user_id"])
            name = member.display_name if member else f"Usuario {row['user_id']}"
            prefix = medals[i] if i < 3 else f"{i+1}."
            lines.append(f"{prefix} **{name}** — {row['coins']:,} monedas")

        embed = discord.Embed(
            title=f"Los mas ricos de {ctx.guild.name}",
            description="\n".join(lines),
            color=BOT_COLOR,
            timestamp=datetime.now(timezone.utc),
        )
        embed.set_footer(text="Aki - Aprendiz Digital")
        await ctx.reply(embed=embed, mention_author=False)

    # ── !tienda ───────────────────────────────────────────────────────────────

    @commands.command(name="tienda", aliases=["shop"],
                      help="Muestra la tienda de titulos comprables con monedas.")
    @commands.guild_only()
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def tienda(self, ctx: commands.Context):
        eco = await self.bot.db.get_economy(ctx.author.id, ctx.guild.id)
        coins = eco["coins"]

        embed = discord.Embed(
            title="Tienda de Aki",
            description=f"Tu saldo: **{coins:,} monedas**\nUsa `!comprar <id>` para comprar un titulo.",
            color=BOT_COLOR,
            timestamp=datetime.now(timezone.utc),
        )

        for item in SHOP_ITEMS:
            can_buy = "Puedes comprarlo" if coins >= item["price"] else "Sin fondos suficientes"
            embed.add_field(
                name=f"`{item['id']}` — {item['name']} ({item['price']:,} monedas)",
                value=f"{item['description']} | {can_buy}",
                inline=False,
            )

        embed.set_footer(text="Aki - Aprendiz Digital")
        await ctx.reply(embed=embed, mention_author=False)

    # ── !comprar ──────────────────────────────────────────────────────────────

    @commands.command(name="comprar", aliases=["buy"],
                      help="Compra un titulo de la tienda con tus monedas.")
    @commands.guild_only()
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def comprar(self, ctx: commands.Context, item_id: str = None):
        if not item_id:
            return await ctx.reply(
                embed=error_embed("Indica el ID del item. Mira `!tienda` para ver las opciones."),
                mention_author=False,
            )

        item = next((i for i in SHOP_ITEMS if i["id"].lower() == item_id.lower()), None)
        if not item:
            return await ctx.reply(
                embed=error_embed(f"No existe ningun item con ID `{item_id}`. Revisa `!tienda`."),
                mention_author=False,
            )

        success, new_balance = await self.bot.db.remove_coins(
            ctx.author.id, ctx.guild.id, item["price"]
        )

        if not success:
            eco = await self.bot.db.get_economy(ctx.author.id, ctx.guild.id)
            return await ctx.reply(
                embed=error_embed(
                    f"No tienes suficientes monedas.\n"
                    f"Necesitas **{item['price']:,}** y tienes **{eco['coins']:,}**."
                ),
                mention_author=False,
            )

        # Update title in the users table
        await self.bot.db.update_title(ctx.author.id, ctx.guild.id, item["name"])

        embed = discord.Embed(
            title="Compra realizada",
            description=(
                f"Ahora tienes el titulo **{item['name']}**.\n\n"
                f"Saldo restante: **{new_balance:,} monedas**"
            ),
            color=BOT_COLOR_SUCCESS,
            timestamp=datetime.now(timezone.utc),
        )
        embed.set_footer(text="Aki - Aprendiz Digital")
        await ctx.reply(embed=embed, mention_author=False)

    # ── !dar (admin) ─────────────────────────────────────────────────────────

    @commands.command(name="dar", aliases=["give"],
                      help="[Admin] Transfiere monedas a un usuario.")
    @commands.guild_only()
    @commands.has_permissions(manage_guild=True)
    async def dar(self, ctx: commands.Context, usuario: discord.Member, cantidad: int):
        if cantidad <= 0:
            return await ctx.reply(
                embed=error_embed("La cantidad debe ser mayor que 0."),
                mention_author=False,
            )
        new_balance = await self.bot.db.add_coins(usuario.id, ctx.guild.id, cantidad)
        embed = discord.Embed(
            title="Monedas transferidas",
            description=(
                f"**+{cantidad:,} monedas** enviadas a {usuario.mention}.\n"
                f"Nuevo saldo: **{new_balance:,} monedas**"
            ),
            color=BOT_COLOR_SUCCESS,
        )
        embed.set_footer(text="Aki - Aprendiz Digital")
        await ctx.reply(embed=embed, mention_author=False)

    # ── Error handler ─────────────────────────────────────────────────────────

    @diario.error
    @saldo.error
    @top_eco.error
    @tienda.error
    @comprar.error
    async def economy_error(self, ctx: commands.Context, error):
        if isinstance(error, commands.CommandOnCooldown):
            await ctx.reply(
                embed=error_embed(f"Espera {error.retry_after:.1f}s antes de usar esto de nuevo."),
                mention_author=False,
                delete_after=5,
            )
        elif isinstance(error, commands.MissingPermissions):
            await ctx.reply(
                embed=error_embed("No tienes permisos para hacer eso."),
                mention_author=False,
            )
        elif isinstance(error, commands.BadArgument):
            await ctx.reply(
                embed=error_embed("Argumento invalido. Revisa como usar el comando con `!help <comando>`."),
                mention_author=False,
            )
        else:
            raise error


async def setup(bot: commands.Bot):
    await bot.add_cog(Economy(bot))
