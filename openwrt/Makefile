#
# Kristina Edge - OpenWrt package
# Детоверс - родительский контроль и защита детей
#

include $(TOPDIR)/rules.mk

PKG_NAME:=kristina-edge
PKG_VERSION:=0.1.0
PKG_RELEASE:=1

PKG_SOURCE_PROTO:=git
PKG_SOURCE_URL:=https://github.com/detivers/detivers.git
PKG_SOURCE_VERSION:=HEAD
PKG_SOURCE:=$(PKG_NAME)-$(PKG_VERSION).tar.gz
PKG_SOURCE_SUBDIR:=$(PKG_NAME)-$(PKG_VERSION)

PKG_MAINTAINER:=Detivers Team <support@detivers.org>
PKG_LICENSE:=GPL-3.0-or-later
PKG_LICENSE_FILES:=LICENSE

PKG_BUILD_PARALLEL:=1
PKG_INSTALL:=1

include $(INCLUDE_DIR)/package.mk

define Package/kristina-edge
  SECTION:=net
  CATEGORY:=Network
  SUBMENU:=Parental Control
  TITLE:=Kristina Edge - AI parental control for routers
  URL:=https://detivers.org
  DEPENDS:=+python3 +python3-pip +iptables +dnsmasq +curl
endef

define Package/kristina-edge/description
  Kristina Edge - AI-powered parental control system that provides:
  - DNS filtering with age-appropriate content blocking
  - Time-based access controls
  - Real-time threat detection
  - Secure communication with Kristina AI counselor
  - Legal compliance (COPPA, GDPR-K, FZ-436)
endef

define Package/kristina-edge/conffiles
/etc/kristina/config.json
/etc/kristina/profiles.json
endef

define Build/Configure
endef

define Build/Compile
endef

define Package/kristina-edge/install
	$(INSTALL_DIR) $(1)/usr/bin
	$(INSTALL_DIR) $(1)/etc/kristina
	$(INSTALL_DIR) $(1)/etc/init.d
	$(INSTALL_DIR) $(1)/usr/lib/kristina
	
	# Main edge agent
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/openwrt/files/kristina-edge $(1)/usr/bin/
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/openwrt/files/kristina-filter $(1)/usr/bin/
	
	# Python modules
	$(CP) $(PKG_BUILD_DIR)/apps/guardian/*.py $(1)/usr/lib/kristina/
	$(CP) $(PKG_BUILD_DIR)/services/kristina-ai/*.py $(1)/usr/lib/kristina/
	
	# Configuration files
	$(INSTALL_CONF) $(PKG_BUILD_DIR)/openwrt/files/config.json $(1)/etc/kristina/
	$(INSTALL_CONF) $(PKG_BUILD_DIR)/openwrt/files/profiles.json $(1)/etc/kristina/
	
	# Init script
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/openwrt/files/kristina-edge.init $(1)/etc/init.d/kristina-edge
endef

define Package/kristina-edge/postinst
#!/bin/sh
if [ -z "$${IPKG_INSTROOT}" ]; then
	echo "Configuring Kristina Edge..."
	/etc/init.d/kristina-edge enable
	
	# Setup iptables rules
	iptables -t nat -N KRISTINA_FILTER 2>/dev/null || true
	iptables -t nat -I PREROUTING -j KRISTINA_FILTER
	
	# Configure dnsmasq
	echo "server=/ads.example.com/" >> /etc/dnsmasq.conf
	echo "address=/block.kristina/127.0.0.1" >> /etc/dnsmasq.conf
	
	/etc/init.d/dnsmasq restart
	/etc/init.d/kristina-edge start
	
	echo "Kristina Edge installed successfully!"
fi
endef

define Package/kristina-edge/prerm
#!/bin/sh
if [ -z "$${IPKG_INSTROOT}" ]; then
	/etc/init.d/kristina-edge stop
	/etc/init.d/kristina-edge disable
fi
endef

$(eval $(call BuildPackage,kristina-edge))
