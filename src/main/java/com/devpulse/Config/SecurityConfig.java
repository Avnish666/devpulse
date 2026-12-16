package com.devpulse.Config;

import com.devpulse.Security.JwtAuthenticationFilter;
import com.devpulse.Security.OAuth2LoginSuccessHandler;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;
import org.springframework.web.cors.CorsConfiguration;
import org.springframework.web.cors.CorsConfigurationSource;
import org.springframework.web.cors.UrlBasedCorsConfigurationSource;

@Configuration
@EnableWebSecurity
@RequiredArgsConstructor
public class SecurityConfig {

    private final OAuth2LoginSuccessHandler successHandler;
    private final JwtAuthenticationFilter jwtAuthenticationFilter;

@Bean
public SecurityFilterChain securityFilterChain(
        HttpSecurity http) throws Exception {

    http
        .cors(cors -> {})
        .csrf(csrf -> csrf.disable())

        .sessionManagement(session ->
            session.sessionCreationPolicy(
                SessionCreationPolicy.STATELESS))

        .exceptionHandling(exception ->
            exception.authenticationEntryPoint(
                (request, response, authException) -> {
                    response.setStatus(
                        HttpServletResponse.SC_UNAUTHORIZED);
                }
            )
        )

        .authorizeHttpRequests(auth -> auth
            .requestMatchers(
                "/login/**",
                "/oauth2/**",
                "/ws/**",
                "/webhook/**",
                "/topic/**",
                "/app/**"
            )
            .permitAll()
            .anyRequest()
            .authenticated())

        .oauth2Login(oauth ->
            oauth.successHandler(successHandler))

        .addFilterBefore(
            jwtAuthenticationFilter,
            UsernamePasswordAuthenticationFilter.class
        );

    return http.build();
}
}
